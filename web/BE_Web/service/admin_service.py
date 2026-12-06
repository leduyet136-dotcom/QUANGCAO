from config.db import get_db_connection


def get_active_user_by_password(password):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id, username, full_name, phone, branch, role
            FROM users
            WHERE password_hash = %s AND is_active = 1
            LIMIT 1
            """,
            (password,),
        )
        user = cursor.fetchone()
        cursor.close()
        return user
    finally:
        if conn:
            conn.close()