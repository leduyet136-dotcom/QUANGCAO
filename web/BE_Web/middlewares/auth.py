from functools import wraps
from flask import request, jsonify, g
from services.user_service import get_active_user_by_password

MASTER_ADMIN_PASSWORD = "tanminh2026"


def require_admin(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        password = request.headers.get("x-admin-password", "").strip()
        if not password:
            return jsonify({"success": False, "message": "Thiếu mật khẩu quản trị!"}), 401

        if password == MASTER_ADMIN_PASSWORD:
            g.current_user = {
                "id": 1,
                "full_name": "Chủ Xưởng Tân Minh",
                "role": "admin",
            }
            return f(*args, **kwargs)

        try:
            user = get_active_user_by_password(password)
            if user:
                g.current_user = user
                return f(*args, **kwargs)
        except Exception as err:
            print("Lỗi xác thực tài khoản:", err)

        return jsonify({"success": False, "message": "Sai mật khẩu quản trị!"}), 401

    return decorated_function