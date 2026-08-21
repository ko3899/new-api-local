import sqlite3
import json
import time

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看现有渠道最大 ID
cur.execute("SELECT MAX(id) FROM channels")
max_id = cur.fetchone()[0] or 0
new_id = max_id + 1
print(f'新渠道 ID: {new_id}')

# 17 个模型
my_models = [
    'deepseek-v4-flash', 'deepseek-v4-pro', 'glm-5', 'glm-5.1',
    'minimax-m2.7', 'kimi-k2.5', 'kimi-k2.6', 'minimax-m2.5',
    'mimo-v2.5-pro', 'qwen3.7-max', 'kimi-k2.7-code', 'glm-5.2',
    'qwen3.8-max', 'deepseek-v4-flash-0731', 'seed-2.1-turbo',
    'seed-2.1-pro', 'deepseek-v4-pro-0813'
]
models_str = ','.join(my_models)

now = int(time.time())

# 插入新渠道 (跟渠道1格式一致, type=1 OpenAI)
cur.execute("""
    INSERT INTO channels (id, type, key, open_ai_organization, test_model, status, name, weight,
        created_time, test_time, response_time, base_url, other, balance, balance_updated_time,
        models, `group`, used_quota, model_mapping, status_code_mapping, priority, auto_ban,
        other_info, tag, setting, param_override, header_override, remark, channel_info, settings)
    VALUES (?, 1, ?, '', NULL, 1, ?, 100, ?, 0, 0, 'https://tokenrhythm.studio', '', 0, 0,
        ?, 'default,vip,svip', 0, '', '', 0, 1,
        '', NULL, '{"force_format":false,"thinking_to_content":false,"proxy":"","pass_through_body_enabled":false,"system_prompt":"","system_prompt_override":false}',
        NULL, NULL, NULL, '{"is_multi_key":false,"multi_key_size":0,"multi_key_status_list":null,"multi_key_polling_index":0,"multi_key_mode":""}',
        '{"disable_task_polling_sleep":false}')
""", (new_id, 'sk_tr_onzs_SBfOCxqvKN84MCBSEB1J-tdmW6O3-0QrD4SXQE', 'TokenRhythm备用', now, models_str))
conn.commit()
print(f'已添加渠道 ID={new_id} (TokenRhythm备用)')

# 添加 abilities 记录 (跟渠道1一样, 三个 group)
groups = ['default', 'vip', 'svip']
added = 0
for model in my_models:
    for group in groups:
        cur.execute("SELECT 1 FROM abilities WHERE model=? AND `group`=? AND channel_id=?", (model, group, new_id))
        if not cur.fetchone():
            cur.execute(
                "INSERT OR IGNORE INTO abilities (`group`, model, channel_id, enabled, priority, weight) VALUES (?, ?, ?, 1, 0, 100)",
                (group, model, new_id)
            )
            added += 1
conn.commit()
print(f'已添加 {added} 条 abilities 记录')

# 确认渠道列表
cur.execute("SELECT id, name, type, status, `group` FROM channels ORDER BY id")
print('\n所有渠道:')
for row in cur.fetchall():
    key_status = '已设置' if True else '空'
    print(f'  id={row[0]} name={row[1]} type={row[2]} status={row[3]} group={row[4]}')

# 确认两个渠道都有这些模型
cur.execute("SELECT channel_id, COUNT(*) FROM abilities WHERE model IN ({}) GROUP BY channel_id".format(
    ','.join(['?']*len(my_models))), my_models)
print('\n各渠道的模型数:')
for row in cur.fetchall():
    print(f'  channel_id={row[0]} 模型数={row[1]}')

conn.close()
print('\n完成! 需要重启 New API')
