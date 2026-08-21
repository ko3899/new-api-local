import sqlite3

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看渠道表结构
cur.execute("PRAGMA table_info(channels)")
cols = [r[1] for r in cur.fetchall()]
print('渠道表字段:', cols)

# 查看现有渠道
cur.execute('SELECT id, name, type, key, base_url, status FROM channels')
print('\n现有渠道:')
for row in cur.fetchall():
    key_display = '已设置' if row[3] else '空'
    print(f'  id={row[0]} name={row[1]} type={row[2]} key={key_display} base_url={row[4]} status={row[5]}')

# 更新渠道 ID=1:填入 key,更新模型列表
api_key = 'sk_tr_LvEwzNYMaTIqHO5FESXBKjD_G2kc2oQTOgWToxgrfas'
models = 'deepseek-v4-flash,deepseek-v4-pro,glm-5,glm-5.1,minimax-m2.7,kimi-k2.5,kimi-k2.6,minimax-m2.5,mimo-v2.5-pro,qwen3.7-max,kimi-k2.7-code,glm-5.2,qwen3.8-max,deepseek-v4-flash-0731,seed-2.1-turbo,seed-2.1-pro,deepseek-v4-pro-0813'

cur.execute("UPDATE channels SET key=?, models=?, name=? WHERE id=1",
            (api_key, models, 'TokenRhythm中转'))
conn.commit()
print(f'\n已更新渠道 ID=1:')
print(f'  name=TokenRhythm中转')
print(f'  key={api_key[:15]}...')
print(f'  models={models}')

# 确认
cur.execute('SELECT id, name, type, key, base_url, models FROM channels WHERE id=1')
row = cur.fetchone()
print(f'\n确认: id={row[0]} name={row[1]} type={row[2]} key={"已设置" if row[3] else "空"} base_url={row[4]}')
print(f'  模型数: {len(row[5].split(","))}')

conn.close()
print('\n完成! 需要重启 New API 让缓存生效')
