import sqlite3
import json

conn = sqlite3.connect('one-api.db')
cur = conn.cursor()

# 所有可能被客户端选择的标准模型名
# 非推理类 -> channel 4 (thinking=false, 映射到 deepseek-v4-flash/pro)
non_thinking_aliases = [
    "gpt-4o", "gpt-4o-mini", "gpt-4", "gpt-4-turbo", "gpt-4-turbo-preview",
    "gpt-3.5-turbo", "gpt-3.5-turbo-16k",
    "gpt-4o-2024-05-13", "gpt-4o-2024-08-06", "gpt-4o-2024-11-20",
    "gpt-4-0125-preview", "gpt-4-1106-preview", "gpt-4-0613",
    "gpt-3.5-turbo-0125", "gpt-3.5-turbo-1106",
    "chatgpt-4o-latest",
    # Claude 非推理（映射到 deepseek-v4-pro）
    "claude-3-opus", "claude-3-opus-20240229",
    "claude-3-sonnet", "claude-3-sonnet-20240229",
    "claude-3-haiku", "claude-3-haiku-20240307",
    "claude-3-5-haiku", "claude-3-5-haiku-20241022",
    # Gemini
    "gemini-pro", "gemini-1.5-pro", "gemini-1.5-flash",
    "gemini-2.0-flash", "gemini-2.0-flash-exp",
    # 通用
    "default", "auto",
]

# 推理类 -> channel 5 (保留 thinking, 映射到 kimi-k2.7-code)
thinking_aliases = [
    "o1", "o1-mini", "o1-preview",
    "o3", "o3-mini", "o3-mini-high",
    "o4-mini",
    "deepseek-r1", "deepseek-reasoner", "deepseek-r1-zero",
    "claude-3-5-sonnet", "claude-3-5-sonnet-20240620",
    "claude-3-5-sonnet-20241022",
    "claude-sonnet-4", "claude-sonnet-4-20250514",
    "claude-3-7-sonnet", "claude-3-7-sonnet-20250219",
]

groups = ['default', 'vip', 'svip']

# 构建映射
mapping4 = {}
for m in non_thinking_aliases:
    if "gpt-4o" in m or "gpt-3.5" in m or "chatgpt" in m or m in ("default", "auto"):
        mapping4[m] = "deepseek-v4-flash"
    elif "gpt-4" in m:
        mapping4[m] = "deepseek-v4-pro"
    elif "claude" in m:
        mapping4[m] = "deepseek-v4-pro"
    elif "gemini" in m:
        mapping4[m] = "deepseek-v4-flash"
    else:
        mapping4[m] = "deepseek-v4-flash"

mapping5 = {}
for m in thinking_aliases:
    mapping5[m] = "kimi-k2.7-code"

# 更新 channel 4
cur.execute("SELECT model_mapping FROM channels WHERE id=4")
existing4 = json.loads(cur.fetchone()[0] or "{}")
existing4.update(mapping4)
cur.execute("UPDATE channels SET model_mapping=? WHERE id=4", (json.dumps(existing4, ensure_ascii=False),))

# 更新 channel 5
cur.execute("SELECT model_mapping FROM channels WHERE id=5")
existing5 = json.loads(cur.fetchone()[0] or "{}")
existing5.update(mapping5)
cur.execute("UPDATE channels SET model_mapping=? WHERE id=5", (json.dumps(existing5, ensure_ascii=False),))

# 更新 models 列表
cur.execute("SELECT models FROM channels WHERE id=4")
m4 = cur.fetchone()[0].split(",")
for m in non_thinking_aliases:
    if m not in m4:
        m4.append(m)
cur.execute("UPDATE channels SET models=? WHERE id=4", (",".join(m4),))

cur.execute("SELECT models FROM channels WHERE id=5")
m5 = cur.fetchone()[0].split(",")
for m in thinking_aliases:
    if m not in m5:
        m5.append(m)
cur.execute("UPDATE channels SET models=? WHERE id=5", (",".join(m5),))

# 更新 abilities
for g in groups:
    for m in non_thinking_aliases:
        cur.execute("INSERT OR IGNORE INTO abilities (`group`, model, channel_id, enabled, priority, weight) VALUES (?, ?, 4, 1, 0, 100)", (g, m))
    for m in thinking_aliases:
        cur.execute("INSERT OR IGNORE INTO abilities (`group`, model, channel_id, enabled, priority, weight) VALUES (?, ?, 5, 1, 0, 100)", (g, m))

conn.commit()

# 统计
cur.execute("SELECT COUNT(*) FROM abilities WHERE channel_id=4")
print(f"channel 4 abilities: {cur.fetchone()[0]}")
cur.execute("SELECT COUNT(*) FROM abilities WHERE channel_id=5")
print(f"channel 5 abilities: {cur.fetchone()[0]}")
cur.execute("SELECT COUNT(*) FROM abilities")
print(f"total abilities: {cur.fetchone()[0]}")

conn.close()
print("\nDone! 已添加大量标准模型别名。")
