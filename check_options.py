import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()
for like in ['%thinking%', '%reason%', '%pass%', '%param%']:
    print('---', like, '---')
    cur.execute("SELECT key,value FROM options WHERE key LIKE ?", (like,))
    for r in cur.fetchall():
        print(r)
conn.close()
