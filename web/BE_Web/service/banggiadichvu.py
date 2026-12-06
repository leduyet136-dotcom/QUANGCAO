from config.db import get_db_connection


def get_active_services():
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM services WHERE is_active = 1 ORDER BY id ASC")
        rows = cursor.fetchall()
        cursor.close()
        return rows
    finally:
        if conn:
            conn.close()


def create_service(data):
    title = str(data.get("title", "")).strip()
    unit_price = int(data.get("unitPrice") or 0)
    unit = str(data.get("unit") or "m²").strip()
    description = str(data.get("description") or "").strip()
    image_url = str(data.get("imageUrl") or "").strip() or None

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO services (title, unit_price, unit, description, image_url)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (title, unit_price, unit, description, image_url),
        )
        conn.commit()
        service_id = cursor.lastrowid
        cursor.close()
        return service_id
    finally:
        if conn:
            conn.close()