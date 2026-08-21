import sqlite3

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看选项表
cur.execute("SELECT key, value FROM options WHERE key LIKE '%self%' OR key LIKE '%Self%' OR key LIKE '%mode%'")
print('自用模式相关设置:')
for row in cur.fetchall():
    print(f'  {row[0]} = {row[1]}')

# 开启自用模式
cur.execute("INSERT OR REPLACE INTO options (key, value) VALUES ('SelfUseModeEnabled', 'true')")
conn.commit()
print('\n已开启自用模式 (SelfUseModeEnabled=true)')

# 确认
cur.execute("SELECT key, value FROM options WHERE key='SelfUseModeEnabled'")
row = cur.fetchone()
print(f'确认: {row[0]} = {row[1]}')

conn.close()
print('完成,需要重启 New API')
