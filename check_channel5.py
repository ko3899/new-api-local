import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()
cur.execute("SELECT * FROM channels WHERE id=5")
row = cur.fetchone()
cols = [d[0] for d in cur.description]
for c, v in zip(cols, row):
    print(f"{c}: {v}")
conn.close()
