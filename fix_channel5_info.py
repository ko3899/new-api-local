import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()

# 从 channel 4 复制 channel_info 和 settings 到 channel 5
cur.execute("SELECT channel_info, settings FROM channels WHERE id=4")
row = cur.fetchone()
print("channel 4 channel_info:", row[0])
print("channel 4 settings:", row[1])

cur.execute("UPDATE channels SET channel_info=?, settings=? WHERE id=5", (row[0], row[1]))
conn.commit()

cur.execute("SELECT channel_info, settings FROM channels WHERE id=5")
row5 = cur.fetchone()
print("channel 5 channel_info:", row5[0])
print("channel 5 settings:", row5[1])
conn.close()
print("Done!")
