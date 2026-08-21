import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()
cur.execute("PRAGMA table_info(abilities)")
for r in cur.fetchall():
    print(r)
print("---")
cur.execute("SELECT * FROM abilities LIMIT 3")
for r in cur.fetchall():
    print(r)
conn.close()
