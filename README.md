# LINE News Assistant

AI ผู้ช่วยรายงานข่าว/ค้นข้อมูล ใช้งานผ่าน LINE ได้ทั้งแชทส่วนตัวและกลุ่ม
รองรับ: ค้นข่าวสด, ราคาหุ้น, ติดตามหัวข้อแล้วรายงานให้ทุกวันอัตโนมัติ

---

## ภาพรวมสิ่งที่ต้องมี

1. บัญชี LINE Official Account + Messaging API channel (ฟรี)
2. เซิร์ฟเวอร์ที่รันโค้ดนี้อยู่ตลอด พร้อม URL แบบ https (แนะนำ Render.com free tier)
3. Anthropic API key (สำหรับให้ Claude ช่วยสรุปข่าว)

---

## ขั้นตอนที่ 1: สร้าง LINE Messaging API Channel

⚠️ **หมายเหตุ:** ตั้งแต่ 4 กันยายน 2024 เป็นต้นมา LINE **ไม่ให้สร้าง Messaging API channel ตรง ๆ จาก Developers Console แล้ว**
ต้องสร้าง LINE Official Account ผ่าน LINE Official Account Manager ก่อน แล้วค่อยเปิดใช้ Messaging API จากตรงนั้น
(อ้างอิง: [ประกาศจาก LINE Developers](https://developers.line.biz/en/news/2024/09/04/no-longer-possible-to-create-messaging-api-channels-from-console/))

ขั้นตอนที่ถูกต้องตอนนี้:

1. เข้า https://www.linebiz.com/th/entry/ (หรือ https://manager.line.biz) แล้วล็อกอิน/สมัคร **LINE Business ID** ด้วยบัญชี LINE หรืออีเมล
2. กรอกฟอร์มสร้าง **LINE Official Account** ใหม่ (ตั้งชื่อบอท, เลือกประเทศ Thailand, หมวดหมู่ ฯลฯ) แล้วยืนยัน
3. เมื่อสร้าง Official Account เสร็จ ให้ล็อกอินเข้า **LINE Official Account Manager** (https://manager.line.biz) → เลือกบัญชีที่สร้าง
4. ไปที่เมนู **Settings (ตั้งค่า) > Messaging API** → กด **Enable Messaging API** (เปิดใช้งาน Messaging API)
   - ระบบจะให้เลือก **Provider** — เลือก Provider เดิมถ้ามี หรือสร้างใหม่ตั้งชื่อบริษัท/ทีมของคุณ
   - กด **Agree** แล้ว **Confirm** — ขั้นตอนนี้จะสร้าง Messaging API channel ให้อัตโนมัติ (แก้ Provider ภายหลังไม่ได้ ให้เลือกให้ดี)
5. หลังเปิดใช้งานแล้ว ไปที่ https://developers.line.biz/console/ ล็อกอินด้วยบัญชีเดียวกับที่ใช้ใน Official Account Manager
   - จะเจอ **Provider** ที่เลือกไว้ พร้อม channel ประเภท Messaging API ที่ถูกสร้างขึ้นให้อัตโนมัติ (ไม่ต้องกด Create channel เอง)
6. เข้า channel นั้น แล้วทำตามนี้ในแท็บ **Messaging API**:
   - เลื่อนหา **Channel access token** → กด Issue เพื่อสร้างโทเคน → คัดลอกเก็บไว้ (ใช้เป็น `LINE_CHANNEL_ACCESS_TOKEN`)
   - ไปแท็บ **Basic settings** หา **Channel secret** → คัดลอกเก็บไว้ (ใช้เป็น `LINE_CHANNEL_SECRET`)
   - เปิด **Use webhook** เป็น ON
   - ในหัวข้อ **Allow bot to join group chats** ให้เปิดเป็น ON (สำคัญ — ถ้าไม่เปิด จะดึงบอทเข้ากลุ่มไม่ได้)
7. กลับไปที่ **LINE Official Account Manager** → Settings → Response settings → ปิด **Chat**, **Greeting message**, **Auto-response messages** ทั้งหมด (กันชนกับบอทของเรา) และเช็คว่า **Webhooks** เปิดอยู่

> เก็บ 2 ค่านี้ไว้ก่อน: `LINE_CHANNEL_ACCESS_TOKEN` และ `LINE_CHANNEL_SECRET`
> ยังไม่ต้องใส่ Webhook URL ตอนนี้ — จะกลับมาใส่หลัง deploy เสร็จ (ขั้นตอนที่ 4)

---

## ขั้นตอนที่ 2: เลือกวิธีสรุปข่าว (สำคัญ — เลือกได้ 4 แบบ)

โค้ดรองรับ 4 โหมด สลับได้ด้วยตัวแปร `SUMMARY_PROVIDER` ตัวเดียว ไม่ต้องแก้โค้ด:

| โหมด | ค่าใช้จ่าย | คุณภาพข้อความ | ต้องมี |
|---|---|---|---|
| `none` (ค่าเริ่มต้น) | ฟรี 100% ตลอดไป | จัดหัวข้อข่าวเรียบ ๆ ไม่ผ่าน AI | ไม่ต้องมีอะไรเพิ่ม |
| `local` | ฟรี (ใช้ AI ในเครื่องคุณเอง) | ขึ้นกับโมเดลที่รันอยู่ | เครื่องรัน AI ต้องเปิดอยู่ตลอด + tunnel |
| `gemini` | ฟรี (Google มี free tier จริง ไม่ต้องผูกบัตร) | AI เรียบเรียงให้อ่านลื่น | `GEMINI_API_KEY` |
| `anthropic` | มีค่าใช้จ่ายเมื่อเครดิตทดลอง ($5 ครั้งแรก) หมด | AI เรียบเรียงคุณภาพดีที่สุด | `ANTHROPIC_API_KEY` ที่มีเครดิต |

**แนะนำ:** เริ่มจาก `none` ให้ใช้งานได้ก่อนฟรี ๆ แล้วค่อยเปลี่ยนเป็นโหมดอื่นทีหลังตามที่สะดวก ส่วน `anthropic` เก็บไว้ใช้ตอนทำเป็นงานจริงจังที่พร้อมจ่ายแล้ว

ถ้าจะใช้โหมด `gemini`: สมัครคีย์ฟรีได้ที่ https://aistudio.google.com/apikey (ล็อกอินด้วยบัญชี Google ธรรมดา ไม่ต้องผูกบัตรเครดิต) แล้วคัดลอกคีย์มาใส่ `GEMINI_API_KEY`

> หมายเหตุ: ถ้าโหมดที่เลือกเกิดพังกลางทาง (เช่น เน็ตมีปัญหา, โควตาหมด) บอทจะสลับไปตอบแบบโหมด `none` ให้อัตโนมัติ เพื่อให้ยังตอบกลับได้เสมอ ไม่เงียบใส่ผู้ใช้

### ถ้าจะใช้โหมด `local` (ต่อกับ AI ในเครื่องตัวเอง เช่น Ollama)

บอทรันอยู่บน Render (คลาวด์) ส่วน Ollama รันอยู่บนเครื่องคุณเอง ทั้งสองฝั่งจึงคุยกันตรง ๆ ไม่ได้
ต้องเปิด **tunnel** ให้ Ollama ของคุณมี URL ที่เข้าถึงได้จากอินเทอร์เน็ตก่อน วิธีที่ง่ายที่สุดคือใช้ **ngrok**:

1. เข้า https://ngrok.com สมัครบัญชีฟรี แล้วติดตั้งโปรแกรมตามคู่มือของเว็บ (มีให้ทั้ง Windows/Mac/Linux)
2. ล็อกอิน ngrok ในเครื่อง ด้วยคำสั่ง (คัดลอก authtoken จากหน้า dashboard ของ ngrok มาใส่):
   ```
   ngrok config add-authtoken <YOUR_AUTHTOKEN>
   ```
3. ไปที่ Dashboard ของ ngrok > **Cloud Edge > Domains** → กด **Create Domain** จะได้โดเมนฟรีถาวรประมาณ
   `your-name.ngrok-free.app` (ใช้ได้ฟรี 1 โดเมนต่อบัญชี ไม่เปลี่ยนไปเรื่อย ๆ เหมือน URL แบบสุ่ม)
4. เช็คว่า Ollama กำลังรันอยู่ที่พอร์ต 11434 ตามปกติ (ค่าเริ่มต้นของ Ollama)
5. เปิด tunnel ด้วยคำสั่ง (แทน `your-name.ngrok-free.app` ด้วยโดเมนที่ได้จากข้อ 3):
   ```
   ngrok http --url=your-name.ngrok-free.app 11434
   ```
   ปล่อยหน้าต่างนี้เปิดค้างไว้ตลอดเวลาที่อยากให้บอทใช้งาน AI local ได้ (ถ้าปิดหน้าต่างนี้หรือปิดเครื่อง บอทจะเรียก AI local ไม่ได้ แต่ยัง fallback ไปตอบแบบ `none` ให้อัตโนมัติ)
6. ตั้งค่าใน Render > Environment:
   - `SUMMARY_PROVIDER` = `local`
   - `LOCAL_AI_BASE_URL` = `https://your-name.ngrok-free.app/v1` (อย่าลืม `/v1` ต่อท้าย)
   - `LOCAL_AI_MODEL` = `gemma-4-31b-it` (หรือชื่อโมเดลอื่นที่ pull ไว้ใน Ollama)
7. กด Save Changes รอ redeploy แล้วทดสอบทักบอทดูได้เลย

> ข้อควรรู้: โมเดล local มักตอบช้ากว่า API คลาวด์ (โดยเฉพาะถ้าเครื่องไม่มี GPU แรง) โค้ดตั้ง timeout ไว้ 60 วินาที ถ้าช้ากว่านั้นจะ fallback เป็นโหมด `none` ให้อัตโนมัติ
> เครื่องที่รัน Ollama + ngrok ต้องเปิดอยู่ตลอดเวลาที่อยากให้ฟีเจอร์นี้ใช้งานได้ ถ้าปิดเครื่องบอทจะยังตอบได้ปกติแค่ไม่มี AI ช่วยสรุป

---

## ขั้นตอนที่ 3: สร้างตารางผู้ติดต่อ (สำหรับคำสั่ง "ติดต่อ <ชื่อ>")

บอทค้นข้อมูลผู้ติดต่อจากตาราง `contacts` ใน PostgreSQL เดียวกับที่ Lab QR Asset Tracker ใช้อยู่
เพิ่ม model นี้เข้าไปใน `schema.prisma` ของโปรเจกต์ asset tracker (ไฟล์เดิม ไม่ต้องสร้างโปรเจกต์ใหม่):

```prisma
model Contact {
  id        Int      @id @default(autoincrement())
  name      String
  phone     String?
  email     String?
  lineId    String?  @map("line_id")
  role      String?
  note      String?
  createdAt DateTime @default(now()) @map("created_at")
  updatedAt DateTime @updatedAt      @map("updated_at")

  @@map("contacts")
}
```

จากนั้นรัน migration ตามปกติในโปรเจกต์ asset tracker:

```bash
npx prisma migrate dev --name add_contacts
```

จะได้ตาราง `contacts` พร้อมใช้ทันที เพิ่มข้อมูลคนได้ผ่าน Prisma Studio (`npx prisma studio`) หรือ SQL ตรง ๆ ก็ได้

**เอา connection string มาใส่ในบอท:**
1. หา connection string ของ Postgres ตัวเดิม (ค่าที่ตั้งไว้ใน `.env` ของโปรเจกต์ asset tracker ตัวแปร `DATABASE_URL`)
2. คัดลอกมาใส่เป็น `DATABASE_URL` ของโปรเจกต์บอทนี้ด้วย (คนละโปรเจกต์ แต่ชี้ไปฐานข้อมูลเดียวกัน)

> บอทเชื่อมด้วย SQL ตรง ๆ ผ่าน psycopg2 ไม่ผ่าน Prisma (เพราะบอทเป็น Python) ใช้ตารางร่วมกับ asset tracker ได้เลยโดยไม่กระทบข้อมูลเดิม เพราะเป็นตารางใหม่แยกต่างหาก

---

## ขั้นตอนที่ 4: เตรียม Anthropic API Key (ข้ามได้ถ้าไม่ใช้โหมด anthropic)

1. เข้า https://console.anthropic.com
2. สร้าง API key แล้วคัดลอกเก็บไว้ (ใช้เป็น `ANTHROPIC_API_KEY`)
3. เช็คเครดิตที่ Plans & Billing ว่ามีวงเงินเหลือ (บัญชีใหม่ได้ทดลองฟรี ~$5 ครั้งเดียว)

---

## ขั้นตอนที่ 5: Deploy ขึ้น Render.com (ฟรี)

1. อัปโหลดโค้ดโปรเจกต์นี้ขึ้น GitHub repo ของคุณ (สร้าง repo ใหม่ แล้ว push โฟลเดอร์นี้ทั้งหมด)
2. เข้า https://render.com → สมัคร/ล็อกอิน (เชื่อมกับ GitHub ได้เลย)
3. กด **New +** → **Web Service** → เลือก repo ที่เพิ่ง push ไป
   - Render จะอ่านไฟล์ `render.yaml` ให้อัตโนมัติ (Runtime: Python, Build/Start command ตั้งไว้แล้ว)
   - เลือก plan **Free**
4. ในหน้า **Environment**, ใส่ตัวแปรตามนี้ (ค่าที่เก็บไว้จากขั้นตอนที่ 1-4):
   - `LINE_CHANNEL_ACCESS_TOKEN`
   - `LINE_CHANNEL_SECRET`
   - `DATABASE_URL` (connection string ของ Postgres ตัวเดียวกับ asset tracker จากขั้นตอนที่ 3)
   - `SUMMARY_PROVIDER` = `none` (ค่าเริ่มต้น ฟรีไม่ต้องมีคีย์ AI — เปลี่ยนเป็น `local`, `gemini` หรือ `anthropic` ทีหลังได้ตามต้องการ)
   - `LOCAL_AI_BASE_URL`, `LOCAL_AI_MODEL` (ใส่เมื่อ `SUMMARY_PROVIDER=local`)
   - `GEMINI_API_KEY` (ใส่เมื่อ `SUMMARY_PROVIDER=gemini`)
   - `ANTHROPIC_API_KEY` (ใส่เมื่อ `SUMMARY_PROVIDER=anthropic`)
   - `DAILY_DIGEST_HOUR` = 8 (ปรับเวลาที่อยากให้ส่งสรุปข่าวประจำวันได้)
5. กด **Create Web Service** แล้วรอ build เสร็จ (สัก 2-3 นาที)
6. เมื่อ deploy สำเร็จ จะได้ URL ประมาณ `https://line-news-bot-xxxx.onrender.com`

### กลับไปตั้งค่า Webhook URL ที่ LINE

1. กลับไปที่ LINE Developers Console > channel ของคุณ > แท็บ **Messaging API**
2. ใส่ **Webhook URL** เป็น `https://<โดเมนของคุณ>.onrender.com/webhook`
3. กด **Verify** — ควรขึ้นสำเร็จ (สีเขียว)

### แก้ปัญหา Free tier "หลับ" (สำคัญ!)

Render free tier จะพักเซิร์ฟเวอร์ถ้าไม่มีคนเรียกใช้ ~15 นาที ทำให้ข้อความแรกที่ทักมาอาจตอบช้า/ไม่ทัน
วิธีแก้ฟรี ๆ: ใช้ https://uptimerobot.com (สมัครฟรี) ตั้ง monitor แบบ HTTP(s) ให้ ping URL หลักของคุณ
(เช่น `https://line-news-bot-xxxx.onrender.com/`) ทุก 5 นาที เซิร์ฟเวอร์จะไม่หลับและตอบเร็วขึ้นมาก

---

## ขั้นตอนที่ 6: เพิ่มบอทเป็นเพื่อนและดึงเข้ากลุ่ม

1. ในหน้า Messaging API ของ channel จะมี **QR code** ให้สแกนเพิ่มเพื่อน — ลองทักคุยดูก่อน
2. เมื่อเพิ่มเพื่อนแล้ว เปิดกลุ่มไลน์ที่ต้องการ → เมนูตั้งค่ากลุ่ม → เชิญ → หาชื่อบอทของคุณ → เพิ่มเข้ากลุ่มได้เลย
   (ถ้าหาไม่เจอ ตรวจสอบว่าเปิด "Allow bot to join group chats" ไว้แล้วในขั้นตอนที่ 1)

---

## วิธีสลับโหมดสรุปข่าวทีหลัง (เช่นจาก none → gemini)

ไม่ต้องแก้โค้ดหรือ redeploy ใหม่ทั้งหมด:

1. ไปที่ Render > service ของคุณ > เมนู **Environment**
2. แก้ค่า `SUMMARY_PROVIDER` เป็น `gemini` (หรือ `anthropic`)
3. ถ้าเปลี่ยนเป็น `gemini` ให้เพิ่ม/แก้ `GEMINI_API_KEY` ด้วย
4. กด **Save Changes** — Render จะ redeploy ให้อัตโนมัติ ใช้เวลาสัก 1-2 นาที

---

## คำสั่งที่ใช้ได้ในแชท/กลุ่ม

| คำสั่ง | ความหมาย |
|---|---|
| `ข่าว` | ดูข่าวเด่นตอนนี้ |
| `หา <คำค้น>` | ค้นข่าวเรื่องนั้นตอนนี้ เช่น `หา ราคาน้ำมัน` |
| `หุ้น <สัญลักษณ์>` | ราคาหุ้นล่าสุด เช่น `หุ้น AAPL` หรือ `หุ้น PTT.BK` |
| `ติดต่อ <ชื่อ/เบอร์/อีเมล>` | ค้นข้อมูลติดต่อคนจากฐานข้อมูล เช่น `ติดต่อ นายเอ` |
| `ติดตาม <หัวข้อ/สัญลักษณ์หุ้น>` | เพิ่มรายการที่จะรายงานให้ทุกวันอัตโนมัติ |
| `เลิกติดตาม <หัวข้อ>` | เอาออกจากรายการติดตาม |
| `รายการติดตาม` | ดูสิ่งที่ติดตามอยู่ |
| `เปิดข่าวประจำวัน` / `ปิดข่าวประจำวัน` | เปิด-ปิดสรุปข่าวรายวัน |
| `ช่วยเหลือ` | แสดงเมนูคำสั่ง |

พิมพ์ข้อความอื่นที่ไม่ตรงคำสั่งไหนเลย บอทจะค้นข่าวเรื่องนั้นให้อัตโนมัติ (ใช้เป็นการค้นหาทั่วไปก็ได้)

---

## รันทดสอบในเครื่องตัวเอง (ถ้าอยากลองก่อน deploy จริง)

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # แล้วแก้ค่าจริงในไฟล์ .env
uvicorn app.main:app --reload --port 8000
```

การทดสอบ webhook จริงจากเครื่องตัวเองต้องเปิด URL ออกสู่อินเทอร์เน็ตชั่วคราวด้วยเครื่องมือ เช่น `ngrok http 8000`
แล้วเอา URL ที่ได้ (`https://xxxx.ngrok-free.app/webhook`) ไปใส่ใน LINE Webhook URL ชั่วคราวระหว่างทดสอบ

---

## โครงสร้างโปรเจกต์

```
line-news-bot/
├── app/
│   ├── main.py        # FastAPI app + webhook + คำสั่งต่าง ๆ
│   ├── db.py          # คิวรีข้อมูลติดต่อจาก PostgreSQL (ตาราง contacts)
│   ├── news.py        # ค้นข่าว (Google News RSS) + สรุปด้วย Claude + ราคาหุ้น (yfinance)
│   ├── line_client.py # ส่งข้อความกลับ/push เข้า LINE
│   ├── scheduler.py   # งานสรุปข่าวประจำวันอัตโนมัติ
│   └── storage.py     # เก็บรายชื่อแชท/กลุ่มและหัวข้อที่ติดตาม (ไฟล์ JSON)
├── data/               # ที่เก็บไฟล์ storage.json (สร้างอัตโนมัติตอนรัน)
├── requirements.txt
├── render.yaml         # ตั้งค่า deploy อัตโนมัติบน Render
├── Procfile
└── .env.example
```

## ข้อจำกัดที่ควรรู้

- ที่เก็บข้อมูลเป็นไฟล์ JSON ธรรมดา เหมาะกับใช้งานส่วนตัว/ทีมเล็ก ถ้ากลุ่ม/ผู้ใช้เยอะมาก ควรย้ายไปใช้ฐานข้อมูลจริง (เช่น PostgreSQL) แทน
- Render free tier ไฟล์ที่เขียนลงดิสก์ (เช่น `data/storage.json`) จะ**หายเมื่อ redeploy** เพราะ free tier ไม่มี persistent disk — ถ้าอยากให้ข้อมูลติดตามอยู่ถาวร ต้องอัปเกรดแผนที่มี persistent disk หรือย้ายไปเก็บใน DB ภายนอก (บอกได้ ช่วยต่อให้ได้)
- ราคาหุ้นจาก yfinance เป็นข้อมูลไม่เป็นทางการ อาจดีเลย์เล็กน้อย ไม่ควรใช้ตัดสินใจซื้อขายจริงแบบเรียลไทม์
