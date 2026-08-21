import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()
cur.execute("SELECT model, channel_id FROM abilities WHERE model LIKE '%claude%' OR model LIKE '%gpt-4o%' OR model LIKE '%o1%'")
for r in cur.fetchall():
    print(r)
conn.close()
