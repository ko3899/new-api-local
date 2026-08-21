import sqlite3
import json

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看两个渠道的 channel_info 原始字节
for cid in [1, 2]:
    cur.execute("SELECT id, name, channel_info FROM channels WHERE id=?", (cid,))
    row = cur.fetchone()
    print(f'渠道{cid}: name={row[1]}')
    ci = row[2]
    print(f'  type={type(ci)} len={len(ci) if ci else 0}')
    if isinstance(ci, bytes):
        print(f'  bytes: {ci}')
        try:
            decoded = ci.decode('utf-8')
            print(f'  decoded: [{decoded}]')
        except:
            print('  cannot decode')
    elif isinstance(ci, str):
        print(f'  str: [{ci}]')
    else:
        print(f'  value: {ci}')

# 直接用渠道1的 channel_info 覆盖渠道2
cur.execute("SELECT channel_info FROM channels WHERE id=1")
row = cur.fetchone()
ch1_info = row[0]
print(f'\n渠道1 channel_info 类型: {type(ch1_info)}')

# 把渠道2的 channel_info 设成和渠道1完全一样
cur.execute("UPDATE channels SET channel_info=? WHERE id=2", (ch1_info,))
conn.commit()
print('已用渠道1的 channel_info 覆盖渠道2')

# 验证
cur.execute("SELECT id, channel_info FROM channels ORDER BY id")
for row in cur.fetchall():
    ci = row[1]
    same = (ci == ch1_info)
    print(f'  渠道{row[0]}: channel_info 相同={same}')

conn.close()
print('\n完成')
