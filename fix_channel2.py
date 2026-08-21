import sqlite3
import json

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看渠道2的 channel_info
cur.execute("SELECT id, name, channel_info FROM channels WHERE id=2")
row = cur.fetchone()
print(f'渠道2: id={row[0]} name={row[1]}')
print(f'  channel_info 原值: [{row[2]}] (长度={len(row[2]) if row[2] else 0})')

# 修复 channel_info - 用正确的空 JSON
correct_info = '{"is_multi_key":false,"multi_key_size":0,"multi_key_status_list":null,"multi_key_polling_index":0,"multi_key_mode":""}'
cur.execute("UPDATE channels SET channel_info=? WHERE id=2", (correct_info,))
conn.commit()

# 确认
cur.execute("SELECT id, name, channel_info FROM channels WHERE id=2")
row = cur.fetchone()
print(f'修复后 channel_info: [{row[2]}]')

# 顺便看看渠道1的 channel_info 对比
cur.execute("SELECT id, channel_info FROM channels WHERE id=1")
row = cur.fetchone()
print(f'渠道1 channel_info: [{row[1]}]')

# 确认两个渠道的 key 都在
cur.execute("SELECT id, name, key, base_url, type, status FROM channels ORDER BY id")
print('\n所有渠道:')
for row in cur.fetchall():
    print(f'  id={row[0]} name={row[1]} type={row[4]} status={row[5]} key={"已设置" if row[2] else "空"} base_url={row[3]}')

conn.close()
print('\n完成')
