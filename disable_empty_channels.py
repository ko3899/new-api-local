import sqlite3

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 禁用余额不足的渠道2和渠道3 (status=2 表示手动禁用)
cur.execute("UPDATE channels SET status=2 WHERE id IN (2, 3)")
conn.commit()

# 确认所有渠道状态
cur.execute("SELECT id, name, status, key FROM channels ORDER BY id")
print('渠道状态 (1=启用, 2=手动禁用, 3=自动禁用):')
for row in cur.fetchall():
    key_short = row[3][:15] + '...' if row[3] else '空'
    print(f'  渠道{row[0]}: {row[1]} | status={row[2]} | key={key_short}')

conn.close()
print('\n已禁用余额不足的渠道2和渠道3')
print('现在只有渠道1和渠道4参与负载均衡')
