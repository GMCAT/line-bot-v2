import os
from dotenv import load_dotenv

load_dotenv()  # โหลดค่าจาก .env ก่อน import โมดูลอื่นที่ต้องใช้ env vars

from fastapi import FastAPI, Request, HTTPException
from linebot.v3 import WebhookParser
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.webhooks import (
    MessageEvent,
    TextMessageContent,
    JoinEvent,
    LeaveEvent,
)

from app import storage, news, line_client, db
from app.scheduler import start_scheduler

app = FastAPI(title="LINE News Assistant")
parser = WebhookParser(os.environ["LINE_CHANNEL_SECRET"])

HELP_TEXT = (
    "🤖 คำสั่งที่ใช้ได้:\n"
    "• ข่าว → ดูข่าวเด่นตอนนี้\n"
    "• หา <คำค้น> → ค้นข่าวเรื่องนั้นตอนนี้ เช่น \"หา ราคาน้ำมัน\"\n"
    "• หุ้น <สัญลักษณ์> → ราคาหุ้นล่าสุด เช่น \"หุ้น AAPL\" หรือ \"หุ้น PTT.BK\"\n"
    "• ติดต่อ <ชื่อ/เบอร์/อีเมล> → ค้นข้อมูลติดต่อคนจากฐานข้อมูล เช่น \"ติดต่อ นายเอ\"\n"
    "• ติดตาม <หัวข้อ/สัญลักษณ์หุ้น> → เพิ่มรายการที่จะรายงานให้ทุกวัน\n"
    "• เลิกติดตาม <หัวข้อ> → เอาออกจากรายการ\n"
    "• รายการติดตาม → ดูสิ่งที่ติดตามอยู่\n"
    "• เปิดข่าวประจำวัน / ปิดข่าวประจำวัน → เปิด-ปิดสรุปข่าวรายวัน\n"
    "• ช่วยเหลือ → แสดงข้อความนี้"
)


def _get_chat_id(event: MessageEvent | JoinEvent) -> tuple[str, str]:
    source = event.source
    if source.type == "group":
        return source.group_id, "group"
    if source.type == "room":
        return source.room_id, "room"
    return source.user_id, "user"


def handle_command(chat_id: str, text: str) -> str:
    t = text.strip()
    low = t.lower()

    if low in ("ช่วยเหลือ", "help", "เมนู", "คำสั่ง"):
        return HELP_TEXT

    if t == "ข่าว":
        items = news.fetch_headlines(query=None, limit=5)
        return news.summarize_headlines("ข่าวเด่นวันนี้", items)

    if t.startswith("หา ") or t.startswith("ค้นหา "):
        query = t.split(" ", 1)[1].strip()
        items = news.fetch_headlines(query=query, limit=5)
        return news.summarize_headlines(query, items)

    if t.startswith("หุ้น "):
        ticker = t.split(" ", 1)[1].strip().upper()
        return news.get_stock_price(ticker)

    if t.startswith("ติดต่อ "):
        query = t.split(" ", 1)[1].strip()
        contacts = db.search_contacts(query)
        if not contacts:
            return f"ไม่พบข้อมูลติดต่อของ \"{query}\" ครับ"
        lines = [f"📇 พบ {len(contacts)} รายการสำหรับ \"{query}\""]
        for c in contacts:
            header = f"👤 {c['name']}"
            if c.get("role"):
                header += f" ({c['role']})"
            lines.append(header)
            if c.get("phone"):
                lines.append(f"   📞 {c['phone']}")
            if c.get("email"):
                lines.append(f"   ✉️ {c['email']}")
            if c.get("line_id"):
                lines.append(f"   💬 Line: {c['line_id']}")
            if c.get("note"):
                lines.append(f"   📝 {c['note']}")
        return "\n".join(lines)

    if t.startswith("ติดตาม "):
        topic = t.split(" ", 1)[1].strip()
        added = storage.add_topic(chat_id, topic)
        storage.set_daily_subscription(chat_id, True)
        return (
            f"เพิ่ม \"{topic}\" เข้ารายการติดตามแล้ว จะรายงานให้ทุกวันครับ"
            if added else f"\"{topic}\" อยู่ในรายการติดตามอยู่แล้วครับ"
        )

    if t.startswith("เลิกติดตาม "):
        topic = t.split(" ", 1)[1].strip()
        removed = storage.remove_topic(chat_id, topic)
        return f"เอา \"{topic}\" ออกจากรายการติดตามแล้วครับ" if removed else f"ไม่พบ \"{topic}\" ในรายการติดตามครับ"

    if t == "รายการติดตาม":
        topics = storage.list_topics(chat_id)
        if not topics:
            return "ยังไม่มีหัวข้อที่ติดตามอยู่ครับ พิมพ์ \"ติดตาม <หัวข้อ>\" เพื่อเพิ่มได้เลย"
        return "📋 รายการที่ติดตามอยู่:\n" + "\n".join(f"• {tp}" for tp in topics)

    if t == "เปิดข่าวประจำวัน":
        storage.set_daily_subscription(chat_id, True)
        return "เปิดสรุปข่าวประจำวันแล้วครับ จะส่งให้ตามเวลาที่ตั้งไว้ทุกวัน"

    if t == "ปิดข่าวประจำวัน":
        storage.set_daily_subscription(chat_id, False)
        return "ปิดสรุปข่าวประจำวันแล้วครับ"

    # ไม่ตรงคำสั่งไหนเลย -> ใช้เป็นคำค้นข่าวทันที (โต้ตอบให้เป็นธรรมชาติ)
    items = news.fetch_headlines(query=t, limit=5)
    return news.summarize_headlines(t, items)


@app.post("/webhook")
async def webhook(request: Request):
    signature = request.headers.get("X-Line-Signature", "")
    body = (await request.body()).decode("utf-8")

    try:
        events = parser.parse(body, signature)
    except InvalidSignatureError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    for event in events:
        if isinstance(event, JoinEvent):
            chat_id, chat_type = _get_chat_id(event)
            storage.register_chat(chat_id, chat_type)
            line_client.reply_text(
                event.reply_token,
                "สวัสดีครับ! ผมเป็นผู้ช่วยรายงานข่าวและค้นข้อมูล\n" + HELP_TEXT,
            )

        elif isinstance(event, LeaveEvent):
            chat_id, _ = _get_chat_id(event)
            storage.remove_chat(chat_id)

        elif isinstance(event, MessageEvent) and isinstance(event.message, TextMessageContent):
            chat_id, chat_type = _get_chat_id(event)
            storage.register_chat(chat_id, chat_type)
            try:
                reply = handle_command(chat_id, event.message.text)
            except Exception as e:
                print(f"[webhook] เกิดข้อผิดพลาดตอนประมวลผลข้อความ: {e}")
                reply = "ขออภัยครับ เกิดข้อผิดพลาดระหว่างประมวลผล ลองใหม่อีกครั้งนะครับ 🙏"
            line_client.reply_text(event.reply_token, reply)

    return "OK"


@app.get("/")
async def health_check():
    return {"status": "ok", "service": "line-news-bot"}


@app.on_event("startup")
async def on_startup():
    start_scheduler()
