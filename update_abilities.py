import sqlite3

models_to_move = ['minimax-m2.7', 'minimax-m2.5', 'kimi-k2.7-code']
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()
cur.execute("UPDATE abilities SET channel_id=5 WHERE model IN (?, ?, ?)", tuple(models_to_move))
print('Rows updated:', cur.rowcount)
conn.commit()
cur.execute("SELECT * FROM abilities WHERE model IN (?, ?, ?)", tuple(models_to_move))
for r in cur.fetchall():
    print(r)
conn.close()
