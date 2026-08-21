import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()
for m in ['claude-3-5-sonnet', 'o1', 'kimi-k2.7-code', 'gpt-4o']:
    cur.execute("SELECT model, channel_id, enabled FROM abilities WHERE model=?", (m,))
    rows = cur.fetchall()
    print(f"{m}: {rows}")
conn.close()
