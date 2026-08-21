import sqlite3
import json

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看渠道4的 param_override
cur.execute("SELECT param_override FROM channels WHERE id=4")
row = cur.fetchone()
print(f'当前 param_override: [{row[0]}]')

# 设置 param_override: 自动给所有请求注入 thinking=false
# 这样客户端不用自己传,中转站自动加
param_override = json.dumps({"thinking": False})
cur.execute("UPDATE channels SET param_override=? WHERE id=4", (param_override,))
conn.commit()

# 确认
cur.execute("SELECT param_override, setting FROM channels WHERE id=4")
row = cur.fetchone()
print(f'更新后 param_override: {row[0]}')
print(f'setting: {row[1]}')

conn.close()
print('\n完成! 已设置参数覆盖: thinking=false')
print('所有经过此渠道的请求都会自动带上 thinking=false')
print('需要重启 New API')
