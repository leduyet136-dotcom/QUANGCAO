import mysql.connector
from mysql.connector import pooling

# Cấu hình kết nối MySQL (Sửa password khớp với máy của bạn)
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "123456789",
    "database": "quangcao_tanminh",
    "charset": "utf8mb4",
}

connection_pool = pooling.MySQLConnectionPool(
    pool_name="tanminh_pool",
    pool_size=10,
    pool_reset_session=True,
    **DB_CONFIG,
)


def get_db_connection():
    return connection_pool.get_connection()