import sqlite3

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看当前所有渠道状态
cur.execute("SELECT id, name, status, key FROM channels ORDER BY id")
print('当前状态:')
for row in cur.fetchall():
    key_short = row[3][:18] + '...' if row[3] else '空'
    print(f'  渠道{row[0]}: {row[1]} | status={row[2]} | key={key_short}')

# 正确设置: 渠道1和4启用(status=1), 渠道2和3禁用(status=2)
cur.execute("UPDATE channels SET status=1 WHERE id IN (1, 4)")
cur.execute("UPDATE channels SET status=2 WHERE id IN (2, 3)")
conn.commit()

print('\n修正后:')
cur.execute("SELECT id, name, status, key FROM channels ORDER BY id")
for row in cur.fetchall():
    key_short = row[3][:18] + '...' if row[3] else '空'
    status_name = {1:'启用', 2:'禁用', 3:'自动禁用'}.get(row[2], str(row[2]))
    print(f'  渠道{row[0]}: {row[1]} | {status_name} | key={key_short}')

conn.close()
print('\n完成')
