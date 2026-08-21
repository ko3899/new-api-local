import sqlite3

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看用户表结构
cur.execute("PRAGMA table_info(users)")
cols = [r[1] for r in cur.fetchall()]
print('用户表字段:', cols)

# 查看所有用户
cur.execute('SELECT id, username, role, quota, used_quota, status FROM users')
print('\n当前用户:')
for row in cur.fetchall():
    print(f'  id={row[0]} username={row[1]} role={row[2]} quota={row[3]} used_quota={row[4]} status={row[5]}')

# 给所有用户设置无限额度 (quota=最大值)
# quota 单位是 1/500000 美元,设一个大数相当于无限
import struct
# 500000 quota = $1, 设 50000000000 = $100000 相当于无限
big_quota = 50000000000

cur.execute("UPDATE users SET quota=?", (big_quota,))
conn.commit()
print(f'\n已给所有用户设置额度: {big_quota} (约 ${big_quota/500000})')

# 确认
cur.execute('SELECT id, username, role, quota FROM users')
for row in cur.fetchall():
    print(f'  id={row[0]} username={row[1]} role={row[2]} quota={row[3]}')

# 同时看看令牌的额度
cur.execute('SELECT id, name, remain_quota, unlimited_quota, status FROM tokens')
print('\n令牌额度:')
for row in cur.fetchall():
    print(f'  id={row[0]} name={row[1]} remain_quota={row[2]} unlimited={row[3]} status={row[4]}')

# 把令牌也设为无限
cur.execute("UPDATE tokens SET unlimited_quota=1, remain_quota=0")
conn.commit()
print('\n已将令牌设为无限额度')

conn.close()
print('完成')
