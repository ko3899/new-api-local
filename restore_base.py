import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()
cur.execute("UPDATE channels SET base_url='https://tokenrhythm.studio' WHERE id=5")
conn.commit()
conn.close()
print('restored channel 5 base_url')
