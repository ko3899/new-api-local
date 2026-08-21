import sqlite3
import json

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 你渠道里的 17 个模型
my_models = [
    'deepseek-v4-flash', 'deepseek-v4-pro', 'glm-5', 'glm-5.1',
    'minimax-m2.7', 'kimi-k2.5', 'kimi-k2.6', 'minimax-m2.5',
    'mimo-v2.5-pro', 'qwen3.7-max', 'kimi-k2.7-code', 'glm-5.2',
    'qwen3.8-max', 'deepseek-v4-flash-0731', 'seed-2.1-turbo',
    'seed-2.1-pro', 'deepseek-v4-pro-0813'
]

# 读取当前 ModelPrice
cur.execute("SELECT value FROM options WHERE key='ModelPrice'")
row = cur.fetchone()
model_price = json.loads(row[0]) if row and row[0] else {}
print(f'当前 ModelPrice 有 {len(model_price)} 个模型')

# 添加我的模型(价格设 0,自用模式不实际扣费)
added = []
for m in my_models:
    if m not in model_price:
        model_price[m] = 0
        added.append(m)

print(f'新增 {len(added)} 个模型: {added}')

# 写回
cur.execute("UPDATE options SET value=? WHERE key='ModelPrice'", (json.dumps(model_price),))
conn.commit()
print(f'已更新 ModelPrice, 现共 {len(model_price)} 个模型')

# 同样处理 ModelRatio (模型倍率)
cur.execute("SELECT value FROM options WHERE key='ModelRatio'")
row = cur.fetchone()
model_ratio = json.loads(row[0]) if row and row[0] else {}
print(f'\n当前 ModelRatio 有 {len(model_ratio)} 个模型')

added2 = []
for m in my_models:
    if m not in model_ratio:
        model_ratio[m] = 0  # 倍率 0 = 免费
        added2.append(m)

print(f'新增 {len(added2)} 个模型到 ModelRatio')

cur.execute("UPDATE options SET value=? WHERE key='ModelRatio'", (json.dumps(model_ratio),))
conn.commit()
print(f'已更新 ModelRatio, 现共 {len(model_ratio)} 个模型')

# 同时把令牌的 group 设为 default (之前是空的)
cur.execute("UPDATE tokens SET `group`='default' WHERE `group`='' OR `group` IS NULL")
conn.commit()
print('\n已将令牌 group 设为 default')

conn.close()
print('\n完成! 需要重启 New API')
