import sqlite3

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看渠道完整 key
cur.execute('SELECT id, name, key FROM channels WHERE id=1')
row = cur.fetchone()
print(f'渠道: id={row[0]} name={row[1]}')
print(f'  key={row[2]}')

# 查看令牌完整 key
cur.execute('SELECT id, name, key, status FROM tokens')
print('\n令牌:')
for row in cur.fetchall():
    print(f'  id={row[0]} name={row[1]} key={row[2]} status={row[3]}')

conn.close()
