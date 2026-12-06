from config.db import get_db_connection


def get_all_projects(category=""):
    sql = "SELECT * FROM projects WHERE 1=1"
    params = []

    if category in ["alu", "led", "office"]:
        sql += " AND category = %s"
        params.append(category)

    sql += " ORDER BY id DESC"

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, tuple(params))
        rows = cursor.fetchall()
        cursor.close()
        return rows
    finally:
        if conn:
            conn.close()


def create_project(data):
    title = str(data.get("title", "")).strip()
    category = data.get("category") if data.get("category") in ["alu", "led", "office"] else "alu"
    description = str(data.get("description") or "").strip()
    image_url = str(data.get("imageUrl", "")).strip()
    branch = str(data.get("branch") or "848 Đường Láng").strip()

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO projects (title, category, description, image_url, branch)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (title, category, description, image_url, branch),
        )
        conn.commit()
        project_id = cursor.lastrowid
        cursor.close()
        return project_id
    finally:
        if conn:
            conn.close()