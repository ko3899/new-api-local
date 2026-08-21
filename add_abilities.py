import sqlite3
import json
import time

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看 abilities 表结构
cur.execute("PRAGMA table_info(abilities)")
cols = [r[1] for r in cur.fetchall()]
print('abilities 表字段:', cols)

# 查看现有 abilities
cur.execute("SELECT COUNT(*) FROM abilities")
count = cur.fetchone()[0]
print(f'当前 abilities 记录数: {count}')

# 查看几条样本
cur.execute("SELECT * FROM abilities LIMIT 3")
for row in cur.fetchall():
    print(f'  样本: {row}')

# 我的 17 个模型
my_models = [
    'deepseek-v4-flash', 'deepseek-v4-pro', 'glm-5', 'glm-5.1',
    'minimax-m2.7', 'kimi-k2.5', 'kimi-k2.6', 'minimax-m2.5',
    'mimo-v2.5-pro', 'qwen3.7-max', 'kimi-k2.7-code', 'glm-5.2',
    'qwen3.8-max', 'deepseek-v4-flash-0731', 'seed-2.1-turbo',
    'seed-2.1-pro', 'deepseek-v4-pro-0813'
]

# 渠道 ID=1, group=default,vip,svip
channel_id = 1
groups = ['default', 'vip', 'svip']
now = int(time.time())

# 为每个模型、每个 group 添加 ability 记录
added = 0
for model in my_models:
    for group in groups:
        # 检查是否已存在 (复合主键,没有 id 列)
        cur.execute("SELECT 1 FROM abilities WHERE model=? AND `group`=? AND channel_id=?", (model, group, channel_id))
        existing = cur.fetchone()
        if not existing:
            cur.execute(
                "INSERT OR IGNORE INTO abilities (`group`, model, channel_id, enabled, priority, weight) VALUES (?, ?, ?, 1, 0, 100)",
                (group, model, channel_id)
            )
            added += 1

conn.commit()
print(f'\n新增 {added} 条 ability 记录')

# 确认
cur.execute("SELECT model, `group`, channel_id, enabled FROM abilities WHERE channel_id=1 ORDER BY model, `group`")
print('渠道1的 abilities:')
for row in cur.fetchall():
    print(f'  model={row[0]} group={row[1]} enabled={row[3]}')

conn.close()
print('\n完成! 需要重启 New API')
