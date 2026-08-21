import sqlite3
import json
import time

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 17 个模型
my_models = [
    'deepseek-v4-flash', 'deepseek-v4-pro', 'glm-5', 'glm-5.1',
    'minimax-m2.7', 'kimi-k2.5', 'kimi-k2.6', 'minimax-m2.5',
    'mimo-v2.5-pro', 'qwen3.7-max', 'kimi-k2.7-code', 'glm-5.2',
    'qwen3.8-max', 'deepseek-v4-flash-0731', 'seed-2.1-turbo',
    'seed-2.1-pro', 'deepseek-v4-pro-0813'
]
models_str = ','.join(my_models)

# 复制渠道1的完整行作为模板
cur.execute("SELECT * FROM channels WHERE id=1")
cols = [d[0] for d in cur.description]
row1 = cur.fetchone()
row1_dict = dict(zip(cols, row1))

# 要添加的两个新 Key
new_channels = [
    (3, 'TokenRhythm-3', 'sk_tr_onzs_SBfOCxqvKN84MCBSEB1J-tdmW6O3-0QrD4SXQE'),
    (4, 'TokenRhythm-4', 'sk_tr_EGE8q0mmOsCp08bftRzhMKsznWrqR-7_U7Q3Y7Ld8K0'),
]

now = int(time.time())
groups = ['default', 'vip', 'svip']

for ch_id, ch_name, ch_key in new_channels:
    # 检查是否已存在
    cur.execute("SELECT id FROM channels WHERE id=?", (ch_id,))
    if cur.fetchone():
        # 已存在,更新 key
        cur.execute("UPDATE channels SET key=?, name=?, status=1 WHERE id=?", (ch_key, ch_name, ch_id))
        print(f'渠道{ch_id} 已存在,已更新 key 和名称')
    else:
        # 复制渠道1的所有字段,只改 id, name, key, created_time, used_quota
        new_row = dict(row1_dict)
        new_row['id'] = ch_id
        new_row['name'] = ch_name
        new_row['key'] = ch_key
        new_row['created_time'] = now
        new_row['used_quota'] = 0
        new_row['test_time'] = 0
        new_row['response_time'] = 0
        new_row['balance'] = 0
        new_row['balance_updated_time'] = 0

        # 构建 INSERT
        placeholders = ','.join(['?'] * len(cols))
        col_names = ','.join([f'`{c}`' for c in cols])
        values = [new_row[c] for c in cols]
        cur.execute(f"INSERT INTO channels ({col_names}) VALUES ({placeholders})", values)
        print(f'渠道{ch_id} ({ch_name}) 已添加')

    # 添加 abilities (确保每个模型每个 group 都有)
    added = 0
    for model in my_models:
        for group in groups:
            cur.execute("SELECT 1 FROM abilities WHERE model=? AND `group`=? AND channel_id=?", (model, group, ch_id))
            if not cur.fetchone():
                cur.execute(
                    "INSERT OR IGNORE INTO abilities (`group`, model, channel_id, enabled, priority, weight) VALUES (?, ?, ?, 1, 0, 100)",
                    (group, model, ch_id)
                )
                added += 1
    print(f'  -> 添加了 {added} 条 abilities 记录')

conn.commit()

# 确认所有渠道
print('\n=== 所有渠道 ===')
cur.execute("SELECT id, name, type, status, `group` FROM channels ORDER BY id")
for row in cur.fetchall():
    print(f'  id={row[0]} name={row[1]} type={row[2]} status={row[3]} group={row[4]}')

# 确认各渠道的模型数
print('\n=== 各渠道模型数 ===')
cur.execute("SELECT channel_id, COUNT(DISTINCT model) FROM abilities GROUP BY channel_id ORDER BY channel_id")
for row in cur.fetchall():
    print(f'  渠道{row[0]}: {row[1]} 个模型')

conn.close()
print('\n完成! 需要重启 New API')
