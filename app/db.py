"""
คิวรีตาราง contacts ใน PostgreSQL เดียวกับที่ Lab QR Asset Tracker ใช้อยู่
เชื่อมตรงด้วย psycopg2 (ไม่ผ่าน Prisma เพราะบอทฝั่งนี้เป็น Python)

ต้องมีตาราง contacts อยู่แล้ว (ดูวิธีสร้างผ่าน Prisma migration ใน README)
โครงสร้างที่คาดไว้:
  contacts(name text, phone text, email text, line_id text, role text, note text)
"""
import os
import psycopg2
import psycopg2.extras


def _connect():
    # sslmode=require ใส่ไว้เผื่อ connection string ไม่ได้ระบุมา
    # (Postgres แบบ cloud ส่วนใหญ่ เช่น Render/Supabase ต้องใช้ SSL)
    dsn = os.environ["DATABASE_URL"]
    return psycopg2.connect(dsn, connect_timeout=10, sslmode=os.getenv("DB_SSLMODE", "require"))


def search_contacts(query: str, limit: int = 5) -> list[dict]:
    """
    ค้นหาแบบ partial/case-insensitive match กับชื่อ, เบอร์โทร, หรืออีเมล
    คืนค่าเป็น list ของ dict — list ว่างถ้าไม่เจอ, โยน exception ถ้าต่อฐานข้อมูลไม่ได้
    (ตัว caller ใน main.py จะดักจับ exception แล้วตอบข้อความ error ให้ผู้ใช้เอง)
    """
    like = f"%{query}%"
    with _connect() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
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
            return [dict(row) for row in cur.fetchall()]
