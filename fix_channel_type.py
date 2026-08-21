import sqlite3

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 把渠道类型从 8(自定义) 改成 1(OpenAI 兼容)
cur.execute("UPDATE channels SET type=1 WHERE id=1")
conn.commit()

# 确认
cur.execute('SELECT id, name, type, base_url, key FROM channels WHERE id=1')
row = cur.fetchone()
print(f'渠道: id={row[0]} name={row[1]} type={row[2]} base_url={row[3]}')
print(f'  key={"已设置" if row[4] else "空"}')

conn.close()
print('已改为 type=1 (OpenAI 兼容), 需要重启')
