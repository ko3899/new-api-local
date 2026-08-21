import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()
cur.execute('SELECT id,name,status,"group",priority,weight FROM channels WHERE id>=4')
for r in cur.fetchall():
    print(r)
conn.close()
