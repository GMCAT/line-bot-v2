"""
คิวรีตาราง contacts ใน PostgreSQL เดียวกับที่ Lab QR Asset Tracker ใช้อยู่
เชื่อมตรงด้วย psycopg (v3) — ไม่ผ่าน Prisma เพราะบอทฝั่งนี้เป็น Python

หมายเหตุ: ใช้ psycopg เวอร์ชัน 3 ไม่ใช่ psycopg2 เพราะ psycopg2-binary ยังไม่มี
wheel รองรับ Python 3.14 ที่ Render ใช้ (ลองแล้วเจอ ImportError: undefined symbol)
psycopg3 มี wheel รองรับ Python 3.14 แล้ว ใช้แทนได้โดยไม่ต้องเปลี่ยนโครงสร้างโค้ดอื่น

ต้องมีตาราง contacts อยู่แล้ว (ดูวิธีสร้างผ่าน Prisma migration ใน README)
โครงสร้างที่คาดไว้:
  contacts(name text, phone text, email text, line_id text, role text, note text)
"""
import os
import psycopg
from psycopg.rows import dict_row


def _connect():
    # sslmode=require ใส่ไว้เผื่อ connection string ไม่ได้ระบุมา
    # (Postgres แบบ cloud ส่วนใหญ่ เช่น Render/Supabase ต้องใช้ SSL)
    dsn = os.environ["DATABASE_URL"]
    sslmode = os.getenv("DB_SSLMODE", "require")
    return psycopg.connect(dsn, connect_timeout=10, sslmode=sslmode, row_factory=dict_row)


def search_contacts(query: str, limit: int = 5) -> list[dict]:
    """
    ค้นหาแบบ partial/case-insensitive match กับชื่อ, เบอร์โทร, หรืออีเมล
    คืนค่าเป็น list ของ dict — list ว่างถ้าไม่เจอ, โยน exception ถ้าต่อฐานข้อมูลไม่ได้
    (ตัว caller ใน main.py จะดักจับ exception แล้วตอบข้อความ error ให้ผู้ใช้เอง)
    """
    like = f"%{query}%"
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT name, phone, email, line_id, role, note
                FROM contacts
                WHERE name ILIKE %s OR phone ILIKE %s OR email ILIKE %s
                ORDER BY name
                LIMIT %s
                """,
                (like, like, like, limit),
            )
            return cur.fetchall()
