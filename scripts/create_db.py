import os
import pymysql

host = os.getenv('MYSQL_HOST', 'localhost')
user = os.getenv('MYSQL_USER', 'root')
password = os.getenv('MYSQL_PASSWORD', '')
port = int(os.getenv('MYSQL_PORT', 3306))

try:
    conn = pymysql.connect(host=host, user=user, password=password, port=port)
    conn.autocommit(True)
    cur = conn.cursor()
    cur.execute("CREATE DATABASE IF NOT EXISTS auction_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    cur.close()
    conn.close()
    print('✅ Database `auction_db` ensured/created.')
except Exception as e:
    print('ERROR:', type(e).__name__, e)
