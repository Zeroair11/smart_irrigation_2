import sqlite3

conn = sqlite3.connect("sensor_logs.db")
c = conn.cursor()

# Kiểm tra tất cả dữ liệu trong bảng logs
c.execute("SELECT * FROM logs ORDER BY timestamp")
rows = c.fetchall()

print("Last 10 logs:")
for row in rows:
    print(row)

conn.close()
