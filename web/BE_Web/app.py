from flask import Flask, request, jsonify, g
from flask_cors import CORS
from db import get_db_connection
from auth import require_admin

app = Flask(__name__)
CORS(
    app,
    resources={r"/api/*": {"origins": "*"}},
    allow_headers=["Content-Type", "x-admin-password"],
    methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
)


# 1. Kiểm tra trạng thái Back-end
@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "brand": "Quảng Cáo Tân Minh (Python Flask API)",
        "slogan": "Làm Biển Từ Tâm - Nâng Tầm Thương Hiệu",
        "status": "API đang hoạt động ổn định",
        "endpoints": {
            "quotes": "/api/quotes",
            "services": "/api/services",
            "projects": "/api/projects",
        },
    })


# 2. Khách hàng gửi yêu cầu báo giá từ Front-end
@app.route("/api/quotes", methods=["POST"])
def create_quote():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()

    if not name or not phone:
        return jsonify({
            "success": False,
            "message": "Vui lòng nhập đầy đủ họ tên và số điện thoại!",
        }), 400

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

        return jsonify({
            "success": True,
            "message": "Đã lưu yêu cầu báo giá vào hệ thống!",
            "quoteId": quote_id,
        }), 201
    except Exception as err:
        print("Lỗi INSERT quotes:", err)
        return jsonify({"success": False, "message": "Lỗi máy chủ cơ sở dữ liệu!"}), 500
    finally:
        if conn:
            conn.close()


# 3. Lấy danh sách khách hàng cho trang Quản trị
@app.route("/api/quotes", methods=["GET"])
@require_admin
def get_all_quotes():
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()
    branch = request.args.get("branch", "").strip()

    try:
        limit = min(max(int(request.args.get("limit", 300)), 1), 1000)
    except ValueError:
        limit = 300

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
        return jsonify({"success": True, "data": rows})
    except Exception as err:
        print("Lỗi SELECT quotes:", err)
        return jsonify({"success": False, "message": "Không thể tải danh sách khách hàng!"}), 500
    finally:
        if conn:
            conn.close()


# 4. Cập nhật trạng thái / phân xưởng / giá chốt
@app.route("/api/quotes/<int:quote_id>", methods=["PATCH"])
@require_admin
def update_quote(quote_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status")
    branch = data.get("branch")
    final_price = data.get("finalPrice")

    valid_statuses = ["Mới", "Đã tư vấn", "Đã chốt đơn", "Đang sản xuất", "Hoàn thành", "Hủy"]
    valid_branches = ["Chưa phân xưởng", "848 Đường Láng", "213 Nguyễn Khang"]

    updates = []
    params = []
    log_actions = []

    if status:
        if status not in valid_statuses:
            return jsonify({"success": False, "message": "Trạng thái không hợp lệ!"}), 400
        updates.append("status = %s")
        params.append(status)
        log_actions.append(f'Đổi trạng thái thành "{status}"')

    if branch and branch in valid_branches:
        updates.append("branch = %s")
        params.append(branch)
        log_actions.append(f'Chuyển về cơ sở "{branch}"')

    if final_price is not None:
        price_val = float(final_price or 0)
        updates.append("final_price = %s")
        params.append(price_val)
        log_actions.append(f"Cập nhật giá chốt: {price_val:,.0f}đ")

    if not updates:
        return jsonify({"success": False, "message": "Không có dữ liệu cần cập nhật!"}), 400

    updates.append("assigned_user_id = %s")
    params.append(g.current_user["id"])
    params.append(quote_id)

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(f"UPDATE quotes SET {', '.join(updates)} WHERE id = %s", tuple(params))

        if cursor.rowcount == 0:
            cursor.close()
            return jsonify({"success": False, "message": "Không tìm thấy yêu cầu!"}), 404

        cursor.execute(
            "INSERT INTO quote_logs (quote_id, user_id, action_note) VALUES (%s, %s, %s)",
            (quote_id, g.current_user["id"], f"{g.current_user['full_name']}: {', '.join(log_actions)}"),
        )
        conn.commit()
        cursor.close()
        return jsonify({"success": True, "message": "Đã cập nhật đơn hàng thành công!"})
    except Exception as err:
        print("Lỗi UPDATE quotes:", err)
        return jsonify({"success": False, "message": "Lỗi cập nhật dữ liệu!"}), 500
    finally:
        if conn:
            conn.close()


# 5. Xóa đơn báo giá (chỉ Admin)
@app.route("/api/quotes/<int:quote_id>", methods=["DELETE"])
@require_admin
def delete_quote(quote_id):
    if g.current_user.get("role") != "admin":
        return jsonify({"success": False, "message": "Chỉ chủ xưởng mới có quyền xóa đơn!"}), 403

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM quotes WHERE id = %s", (quote_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()

        if deleted == 0:
            return jsonify({"success": False, "message": "Không tìm thấy yêu cầu!"}), 404
        return jsonify({"success": True, "message": "Đã xóa yêu cầu!"})
    except Exception as err:
        print("Lỗi DELETE quotes:", err)
        return jsonify({"success": False, "message": "Lỗi xóa dữ liệu!"}), 500
    finally:
        if conn:
            conn.close()
# 6. Lấy bảng giá dịch vụ & công trình mẫu
@app.route("/api/services", methods=["GET"])
def get_services():
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM services WHERE is_active = 1 ORDER BY id ASC")
        rows = cursor.fetchall()
        cursor.close()
        return jsonify({"success": True, "data": rows})
    except Exception as err:
        print("Lỗi SELECT services:", err)
        return jsonify({"success": False, "message": "Lỗi tải bảng giá dịch vụ!"}), 500
    finally:
        if conn:
            conn.close()


@app.route("/api/projects", methods=["GET"])
def get_projects():
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM projects ORDER BY id DESC")
        rows = cursor.fetchall()
        cursor.close()
        return jsonify({"success": True, "data": rows})
    except Exception as err:
        print("Lỗi SELECT projects:", err)
        return jsonify({"success": False, "message": "Lỗi tải danh sách công trình!"}), 500
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    print("Back-end Python (Flask) Quang Cao Tan Minh dang chay tai: http://localhost:3000")
    app.run(host="0.0.0.0", port=3000, debug=True)