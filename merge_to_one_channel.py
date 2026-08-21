import sqlite3
import json

conn = sqlite3.connect('one-api.db')
cur = conn.cursor()

# 所有原始模型 + 别名，全部放到 channel 4
all_models = [
    # 原始模型
    'deepseek-v4-flash','deepseek-v4-pro','glm-5','glm-5.1','minimax-m2.7',
    'kimi-k2.5','kimi-k2.6','minimax-m2.5','mimo-v2.5-pro','qwen3.7-max',
    'kimi-k2.7-code','glm-5.2','qwen3.8-max','deepseek-v4-flash-0731',
    'seed-2.1-turbo','seed-2.1-pro','deepseek-v4-pro-0813',
    # 非推理别名 -> deepseek-v4-flash/pro
    'gpt-4o','gpt-4o-mini','gpt-4','gpt-4-turbo','gpt-4-turbo-preview',
    'gpt-3.5-turbo','gpt-3.5-turbo-16k',
    'gpt-4o-2024-05-13','gpt-4o-2024-08-06','gpt-4o-2024-11-20',
    'gpt-4-0125-preview','gpt-4-1106-preview','gpt-4-0613',
    'gpt-3.5-turbo-0125','gpt-3.5-turbo-1106',
    'chatgpt-4o-latest','default','auto',
    'claude-3-opus','claude-3-opus-20240229',
    'claude-3-sonnet','claude-3-sonnet-20240229',
    'claude-3-haiku','claude-3-haiku-20240307',
    'claude-3-5-haiku','claude-3-5-haiku-20241022',
    'gemini-pro','gemini-1.5-pro','gemini-1.5-flash',
    'gemini-2.0-flash','gemini-2.0-flash-exp',
    # 推理别名 -> kimi-k2.7-code
    'o1','o1-mini','o1-preview',
    'o3','o3-mini','o3-mini-high','o4-mini',
    'deepseek-r1','deepseek-reasoner','deepseek-r1-zero',
    'claude-3-5-sonnet','claude-3-5-sonnet-20240620','claude-3-5-sonnet-20241022',
    'claude-sonnet-4','claude-sonnet-4-20250514',
    'claude-3-7-sonnet','claude-3-7-sonnet-20250219',
]

# model_mapping: 所有别名映射到实际模型
non_thinking_map = {
    "gpt-4o": "deepseek-v4-flash", "gpt-4o-mini": "deepseek-v4-flash",
    "gpt-4": "deepseek-v4-pro", "gpt-4-turbo": "deepseek-v4-pro",
    "gpt-4-turbo-preview": "deepseek-v4-pro",
    "gpt-3.5-turbo": "deepseek-v4-flash", "gpt-3.5-turbo-16k": "deepseek-v4-flash",
    "gpt-4o-2024-05-13": "deepseek-v4-flash", "gpt-4o-2024-08-06": "deepseek-v4-flash",
    "gpt-4o-2024-11-20": "deepseek-v4-flash",
    "gpt-4-0125-preview": "deepseek-v4-pro", "gpt-4-1106-preview": "deepseek-v4-pro",
    "gpt-4-0613": "deepseek-v4-pro",
    "gpt-3.5-turbo-0125": "deepseek-v4-flash", "gpt-3.5-turbo-1106": "deepseek-v4-flash",
    "chatgpt-4o-latest": "deepseek-v4-flash",
    "default": "deepseek-v4-flash", "auto": "deepseek-v4-flash",
    "claude-3-opus": "deepseek-v4-pro", "claude-3-opus-20240229": "deepseek-v4-pro",
    "claude-3-sonnet": "deepseek-v4-pro", "claude-3-sonnet-20240229": "deepseek-v4-pro",
    "claude-3-haiku": "deepseek-v4-flash", "claude-3-haiku-20240307": "deepseek-v4-flash",
    "claude-3-5-haiku": "deepseek-v4-flash", "claude-3-5-haiku-20241022": "deepseek-v4-flash",
    "gemini-pro": "deepseek-v4-flash", "gemini-1.5-pro": "deepseek-v4-pro",
    "gemini-1.5-flash": "deepseek-v4-flash",
    "gemini-2.0-flash": "deepseek-v4-flash", "gemini-2.0-flash-exp": "deepseek-v4-flash",
}

thinking_map = {
    "o1": "kimi-k2.7-code", "o1-mini": "kimi-k2.7-code", "o1-preview": "kimi-k2.7-code",
    "o3": "kimi-k2.7-code", "o3-mini": "kimi-k2.7-code", "o3-mini-high": "kimi-k2.7-code",
    "o4-mini": "kimi-k2.7-code",
    "deepseek-r1": "kimi-k2.7-code", "deepseek-reasoner": "kimi-k2.7-code",
    "deepseek-r1-zero": "kimi-k2.7-code",
    "claude-3-5-sonnet": "kimi-k2.7-code", "claude-3-5-sonnet-20240620": "kimi-k2.7-code",
    "claude-3-5-sonnet-20241022": "kimi-k2.7-code",
    "claude-sonnet-4": "kimi-k2.7-code", "claude-sonnet-4-20250514": "kimi-k2.7-code",
    "claude-3-7-sonnet": "kimi-k2.7-code", "claude-3-7-sonnet-20250219": "kimi-k2.7-code",
}

full_map = {}
full_map.update(non_thinking_map)
full_map.update(thinking_map)

# 更新 channel 4: 所有模型 + model_mapping + 移除 param_override
cur.execute("UPDATE channels SET models=?, model_mapping=?, param_override=NULL WHERE id=4",
            (",".join(all_models), json.dumps(full_map, ensure_ascii=False)))

# 禁用 channel 5
cur.execute("UPDATE channels SET status=2 WHERE id=5")

# 更新 abilities: 所有模型别名都指向 channel 4
groups = ['default', 'vip', 'svip']
for g in groups:
    for m in all_models:
        # 先删除已有的，再插入 channel 4
        cur.execute("DELETE FROM abilities WHERE `group`=? AND model=?", (g, m))
        cur.execute("INSERT INTO abilities (`group`, model, channel_id, enabled, priority, weight) VALUES (?, ?, 4, 1, 0, 100)", (g, m))

conn.commit()

# 验证
cur.execute("SELECT COUNT(*) FROM abilities WHERE channel_id=4")
print(f"channel 4 abilities: {cur.fetchone()[0]}")
cur.execute("SELECT COUNT(*) FROM abilities WHERE channel_id=5 AND enabled=1")
print(f"channel 5 enabled abilities: {cur.fetchone()[0]}")
cur.execute("SELECT model FROM abilities WHERE model='claude-3-5-sonnet' AND channel_id=4")
print(f"claude-3-5-sonnet in channel 4: {cur.fetchall()}")

conn.close()
print("\nDone! 所有模型和别名已合并到 channel 4，param_override 已移除。")
print("thinking=false 将由代理层根据模型名注入。")
