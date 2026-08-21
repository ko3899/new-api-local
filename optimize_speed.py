import sqlite3
import json

db = r'H:\项目\本地中转站\new-api-local\one-api.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# 1. 渠道4: 开启 pass_through_body_enabled (请求体透传)
cur.execute("SELECT setting FROM channels WHERE id=4")
row = cur.fetchone()
setting = json.loads(row[0])
setting['pass_through_body_enabled'] = True
setting['thinking_to_content'] = False  # 不把思考转成内容
cur.execute("UPDATE channels SET setting=? WHERE id=4", (json.dumps(setting),))
print('渠道4: 已开启 pass_through_body_enabled')

# 2. 系统设置: 开启全局请求体透传
cur.execute("INSERT OR REPLACE INTO options (key, value) VALUES ('global.pass_through_request_enabled', 'true')")
print('系统: 已开启 global.pass_through_request_enabled')

# 3. 流式缓存队列长度设大一点 (默认0=不缓存,设为100)
cur.execute("INSERT OR REPLACE INTO options (key, value) VALUES ('StreamCacheQueueLength', '100')")
print('系统: StreamCacheQueueLength = 100')

# 4. 开启磁盘缓存 (加速重复请求)
cur.execute("INSERT OR REPLACE INTO options (key, value) VALUES ('performance_setting.disk_cache_enabled', 'true')")
print('系统: 已开启 disk_cache_enabled')

conn.commit()

# 确认
cur.execute("SELECT key, value FROM options WHERE key IN ('global.pass_through_request_enabled', 'StreamCacheQueueLength', 'performance_setting.disk_cache_enabled')")
print('\n确认:')
for row in cur.fetchall():
    print(f'  {row[0]} = {row[1]}')

cur.execute("SELECT setting FROM channels WHERE id=4")
print(f'  channel setting = {cur.fetchone()[0]}')

conn.close()
print('\n完成! 需要重启 New API')
