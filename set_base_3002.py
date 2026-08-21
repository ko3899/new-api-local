import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()
cur.execute("UPDATE channels SET base_url='http://localhost:3002' WHERE id=5")
conn.commit()
conn.close()
print('updated channel 5 base_url to http://localhost:3002')
