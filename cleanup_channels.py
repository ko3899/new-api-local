import sqlite3

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看当前渠道
cur.execute("SELECT id, name, status, key FROM channels ORDER BY id")
print('删除前:')
for row in cur.fetchall():
    key_short = row[3][:20] + '...' if row[3] else '空'
    print(f'  渠道{row[0]}: {row[1]} | status={row[2]} | key={key_short}')

# 删除渠道 1, 2, 3 (保留渠道4)
cur.execute("DELETE FROM channels WHERE id IN (1, 2, 3)")
deleted_ch = cur.rowcount

# 删除对应的 abilities
cur.execute("DELETE FROM abilities WHERE channel_id IN (1, 2, 3)")
deleted_ab = cur.rowcount

# 把渠道4改名为更清晰的名字,确保启用
cur.execute("UPDATE channels SET name='TokenRhythm', status=1 WHERE id=4")
conn.commit()

# 确认
print(f'\n已删除 {deleted_ch} 个渠道, {deleted_ab} 条 abilities')
print('\n删除后:')
cur.execute("SELECT id, name, status, key FROM channels ORDER BY id")
for row in cur.fetchall():
    key_short = row[3][:20] + '...' if row[3] else '空'
    print(f'  渠道{row[0]}: {row[1]} | status={row[2]} | key={key_short}')

# 确认 abilities
cur.execute("SELECT channel_id, COUNT(DISTINCT model) FROM abilities GROUP BY channel_id")
for row in cur.fetchall():
    print(f'  渠道{row[0]}: {row[1]} 个模型')

conn.close()
print('\n完成! 需要重启 New API')
