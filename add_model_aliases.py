import sqlite3
import json

conn = sqlite3.connect('one-api.db')
cur = conn.cursor()

# channel 4: 普通模型，thinking=false
# 加上标准模型名映射，让 zcode 等只认标准名的客户端也能用
mapping4 = json.dumps({
    "gpt-4o": "deepseek-v4-flash",
    "gpt-4o-mini": "deepseek-v4-flash",
    "gpt-4": "deepseek-v4-pro",
    "gpt-4-turbo": "deepseek-v4-pro",
    "gpt-3.5-turbo": "deepseek-v4-flash",
    "claude-3-5-sonnet": "kimi-k2.7-code",
    "claude-3-5-sonnet-20241022": "kimi-k2.7-code",
    "claude-sonnet-4": "kimi-k2.7-code",
}, ensure_ascii=False)

# channel 5: thinking 模型
mapping5 = json.dumps({
    "o1": "kimi-k2.7-code",
    "o1-mini": "kimi-k2.7-code",
    "o3": "kimi-k2.7-code",
    "o3-mini": "kimi-k2.7-code",
    "o4-mini": "kimi-k2.7-code",
    "deepseek-r1": "kimi-k2.7-code",
    "deepseek-reasoner": "kimi-k2.7-code",
}, ensure_ascii=False)

cur.execute("UPDATE channels SET model_mapping=? WHERE id=4", (mapping4,))
cur.execute("UPDATE channels SET model_mapping=? WHERE id=5", (mapping5,))

# 同时把这些标准模型名也加到 models 列表里，让 /v1/models 能返回它们
cur.execute("SELECT models FROM channels WHERE id=4")
m4 = cur.fetchone()[0]
extra4 = "gpt-4o,gpt-4o-mini,gpt-4,gpt-4-turbo,gpt-3.5-turbo,claude-3-5-sonnet,claude-3-5-sonnet-20241022,claude-sonnet-4"
new4 = m4 + "," + extra4
cur.execute("UPDATE channels SET models=? WHERE id=4", (new4,))

cur.execute("SELECT models FROM channels WHERE id=5")
m5 = cur.fetchone()[0]
extra5 = "o1,o1-mini,o3,o3-mini,o4-mini,deepseek-r1,deepseek-reasoner"
new5 = m5 + "," + extra5
cur.execute("UPDATE channels SET models=? WHERE id=5", (new5,))

conn.commit()

# 把标准模型名也加到 abilities 表里
groups = ['default', 'vip', 'svip']
standard_models_4 = ["gpt-4o", "gpt-4o-mini", "gpt-4", "gpt-4-turbo", "gpt-3.5-turbo",
                      "claude-3-5-sonnet", "claude-3-5-sonnet-20241022", "claude-sonnet-4"]
standard_models_5 = ["o1", "o1-mini", "o3", "o3-mini", "o4-mini", "deepseek-r1", "deepseek-reasoner"]

for g in groups:
    for m in standard_models_4:
        cur.execute("INSERT OR IGNORE INTO abilities (`group`, model, channel_id, enabled, priority, weight) VALUES (?, ?, 4, 1, 0, 100)", (g, m))
    for m in standard_models_5:
        cur.execute("INSERT OR IGNORE INTO abilities (`group`, model, channel_id, enabled, priority, weight) VALUES (?, ?, 5, 1, 0, 100)", (g, m))

conn.commit()

# 验证
cur.execute("SELECT model, channel_id FROM abilities WHERE model IN ('gpt-4o','o1','claude-3-5-sonnet','deepseek-r1') ORDER BY model")
for r in cur.fetchall():
    print(r)

print("\nchannel 4 model_mapping:", mapping4)
print("channel 5 model_mapping:", mapping5)
conn.close()
print("\nDone!")
