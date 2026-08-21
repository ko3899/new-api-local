import sqlite3
import json
import time

models = [
    'deepseek-v4-flash','deepseek-v4-pro','glm-5','glm-5.1','minimax-m2.7',
    'kimi-k2.5','kimi-k2.6','minimax-m2.5','mimo-v2.5-pro','qwen3.7-max',
    'kimi-k2.7-code','glm-5.2','qwen3.8-max','deepseek-v4-flash-0731',
    'seed-2.1-turbo','seed-2.1-pro','deepseek-v4-pro-0813'
]

thinking_models = ['minimax-m2.7', 'minimax-m2.5', 'kimi-k2.7-code']
non_thinking_models = [m for m in models if m not in thinking_models]

conn = sqlite3.connect('one-api.db')
cur = conn.cursor()

# channel 4: non-thinking, force thinking=false
setting = '{"force_format":false,"thinking_to_content":false,"proxy":"","pass_through_body_enabled":false,"system_prompt":"","system_prompt_override":false,"pass_through_request_enabled":false}'
param = json.dumps({"thinking": False})
cur.execute(
    "UPDATE channels SET models=?, setting=?, param_override=? WHERE id=4",
    (','.join(non_thinking_models), setting, param)
)
print('Updated channel 4 with non-thinking models:', non_thinking_models)

# channel 5: thinking-required models, no param_override
key = 'sk_tr_EGE8q0mmOsCp08bftRzhMKsznWrqR-7_U7Q3Y7Ld8K0'
base = 'https://tokenrhythm.studio'
t = int(time.time())
cur.execute(
    "INSERT INTO channels (type, key, status, name, weight, created_time, base_url, models, \"group\", priority, setting, param_override, test_time, response_time) "
    "VALUES (1, ?, 1, ?, 1, ?, ?, ?, 'default,vip,svip', 1, ?, NULL, ?, 0)",
    (key, 'TokenRhythm-Thinking', t, base, ','.join(thinking_models), setting, t)
)
print('Inserted channel 5 for thinking models:', thinking_models)

conn.commit()
conn.close()
print('Done')
