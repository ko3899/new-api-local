import sqlite3
import json

conn = sqlite3.connect('one-api.db')
cur = conn.cursor()

# 把 claude 系列别名从 channel 4 移到 channel 5（因为它们映射到 kimi-k2.7-code，需要 thinking）
claude_models = ["claude-3-5-sonnet", "claude-3-5-sonnet-20241022", "claude-sonnet-4"]
for m in claude_models:
    cur.execute("UPDATE abilities SET channel_id=5 WHERE model=?", (m,))

# 更新 channel 4 的 model_mapping：去掉 claude 映射
mapping4 = json.dumps({
    "gpt-4o": "deepseek-v4-flash",
    "gpt-4o-mini": "deepseek-v4-flash",
    "gpt-4": "deepseek-v4-pro",
    "gpt-4-turbo": "deepseek-v4-pro",
    "gpt-3.5-turbo": "deepseek-v4-flash",
}, ensure_ascii=False)
cur.execute("UPDATE channels SET model_mapping=? WHERE id=4", (mapping4,))

# 更新 channel 5 的 model_mapping：加上 claude 映射
mapping5 = json.dumps({
    "o1": "kimi-k2.7-code",
    "o1-mini": "kimi-k2.7-code",
    "o3": "kimi-k2.7-code",
    "o3-mini": "kimi-k2.7-code",
    "o4-mini": "kimi-k2.7-code",
    "deepseek-r1": "kimi-k2.7-code",
    "deepseek-reasoner": "kimi-k2.7-code",
    "claude-3-5-sonnet": "kimi-k2.7-code",
    "claude-3-5-sonnet-20241022": "kimi-k2.7-code",
    "claude-sonnet-4": "kimi-k2.7-code",
}, ensure_ascii=False)
cur.execute("UPDATE channels SET model_mapping=? WHERE id=5", (mapping5,))

# 把 claude 模型名从 channel 4 的 models 列表移到 channel 5
cur.execute("SELECT models FROM channels WHERE id=4")
m4 = cur.fetchone()[0]
for m in claude_models:
    m4 = m4.replace("," + m, "").replace(m + ",", "").replace(m, "")
cur.execute("UPDATE channels SET models=? WHERE id=4", (m4,))

cur.execute("SELECT models FROM channels WHERE id=5")
m5 = cur.fetchone()[0]
for m in claude_models:
    if m not in m5:
        m5 = m5 + "," + m
cur.execute("UPDATE channels SET models=? WHERE id=5", (m5,))

conn.commit()

# 验证
cur.execute("SELECT model, channel_id FROM abilities WHERE model IN ('claude-3-5-sonnet','gpt-4o','o1') ORDER BY model")
for r in cur.fetchall():
    print(r)

print("\nchannel 4 mapping:", mapping4)
print("channel 5 mapping:", mapping5)
conn.close()
print("\nDone!")
