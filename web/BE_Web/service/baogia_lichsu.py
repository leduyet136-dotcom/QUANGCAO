from config.db import get_db_connection


def create_quote(data):
    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    sign_type = str(data.get("signType") or "Chưa chọn loại biển").strip()
    note = str(data.get("note") or "").strip()
    source = str(data.get("source") or "Form tư vấn nhanh").strip()

    try:
        estimated_price = float(data.get("estimatedPrice") or 0)
    except (ValueError, TypeError):
        estimated_price = 0

    valid_branches = ["Chưa phân xưởng", "848 Đường Láng", "213 Nguyễn Khang"]
    branch = data.get("branch") if data.get("branch") in valid_branches else "Chưa phân xưởng"

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO quotes (name, phone, sign_type, note, estimated_price, source, branch)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (name, phone, sign_type, note, estimated_price, source, branch),
        )
        conn.commit()
        quote_id = cursor.lastrowid
        cursor.close()
        return quote_id
    finally:
        if conn:
            conn.close()


def get_all_quotes(search="", status="", branch="", limit=300):
    sql = """
        SELECT q.id, q.name, q.phone, q.sign_type AS signType, q.note,
               CAST(q.estimated_price AS DOUBLE) AS estimatedPrice,
               CAST(q.final_price AS DOUBLE) AS finalPrice,
               q.source, q.branch, q.status,
               u.full_name AS assignedTo,
               DATE_FORMAT(q.created_at, '%H:%i:%s %d/%m/%Y') AS createdAt
        FROM quotes q
        LEFT JOIN users u ON q.assigned_user_id = u.id
        WHERE 1=1
    """
    params = []

    if status:
        sql += " AND q.status = %s"
        params.append(status)
    if branch:
        sql += " AND q.branch = %s"
        params.append(branch)
    if search:
        sql += " AND (q.phone LIKE %s OR q.name LIKE %s)"
        keyword = f"%{search}%"
        params.extend([keyword, keyword])

    sql += f" ORDER BY q.id DESC LIMIT {limit}"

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


def update_quote(quote_id, updates, params, log_actions, current_user):
    updates.append("assigned_user_id = %s")
    params.append(current_user["id"])
    params.append(quote_id)

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(f"UPDATE quotes SET {', '.join(updates)} WHERE id = %s", tuple(params))

        if cursor.rowcount == 0:
            cursor.close()
            return False

        cursor.execute(
            "INSERT INTO quote_logs (quote_id, user_id, action_note) VALUES (%s, %s, %s)",
            (quote_id, current_user["id"], f"{current_user['full_name']}: {', '.join(log_actions)}"),
        )
        conn.commit()
        cursor.close()
        return True
    finally:
        if conn:
            conn.close()


def delete_quote(quote_id):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM quotes WHERE id = %s", (quote_id,))
        conn.commit()
        deleted = cursor.rowcount > 0
        cursor.close()
        return deleted
    finally:
        if conn:
            conn.close()