import sqlite3
import json

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 查看所有选项
cur.execute("SELECT key, value FROM options")
opts = {row[0]: row[1] for row in cur.fetchall()}

# 关键设置检查
keys_to_check = [
    'DefaultUseAutoGroup', 'AutoGroups', 'SelfUseModeEnabled',
    'ModelPrice', 'ModelRatio', 'GroupRatio', 'UserUsableGroups',
    'group_ratio_setting.group_ratio'
]
print('=== 关键设置 ===')
for k in keys_to_check:
    if k in opts:
        v = opts[k]
        if len(v) > 200:
            v = v[:200] + '...'
        print(f'{k} = {v}')
    else:
        print(f'{k} = (不存在)')

# 开启自动分组 - 这会让所有渠道自动可用于所有分组
print('\n=== 开启自动分组 ===')
cur.execute("INSERT OR REPLACE INTO options (key, value) VALUES ('DefaultUseAutoGroup', 'true')")
conn.commit()
print('DefaultUseAutoGroup = true')

# 确认 AutoGroups 包含 default
if 'AutoGroups' in opts:
    ag = json.loads(opts['AutoGroups'])
    print(f'AutoGroups 当前: {ag}')
    if 'default' not in ag:
        ag.append('default')
        cur.execute("UPDATE options SET value=? WHERE key='AutoGroups'", (json.dumps(ag),))
        conn.commit()
        print(f'AutoGroups 更新为: {ag}')

conn.close()
print('\n完成')
