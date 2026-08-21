import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()
cur.execute("SELECT * FROM abilities WHERE model LIKE '%kimi-k2.7-code%'")
for r in cur.fetchall():
    print(r)
conn.close()
