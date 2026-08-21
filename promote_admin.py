import sqlite3

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看用户表
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%user%'")
print('用户表:', cur.fetchall())

# 查看当前用户
cur.execute('SELECT id, username, role, status FROM users')
print('当前用户:')
for row in cur.fetchall():
    print(f'  id={row[0]} username={row[1]} role={row[2]} status={row[3]}')

# 提升 admin 为 root (role=100)
cur.execute("UPDATE users SET role=100 WHERE username='admin'")
conn.commit()
print('\n已将 admin 提升为 root (role=100)')

# 确认
cur.execute('SELECT id, username, role, status FROM users')
print('更新后:')
for row in cur.fetchall():
    print(f'  id={row[0]} username={row[1]} role={row[2]} status={row[3]}')

conn.close()
print('完成')
