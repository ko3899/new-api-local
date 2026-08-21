import sqlite3
conn = sqlite3.connect('one-api.db')
cur = conn.cursor()

# 检查 channel 5 的 abilities
cur.execute("SELECT model, channel_id FROM abilities WHERE channel_id=5 ORDER BY model")
rows = cur.fetchall()
print(f"channel 5 abilities count: {len(rows)}")
for r in rows:
    print(r)

print("\n--- 检查特定别名 ---")
for m in ['claude-3-5-sonnet', 'o1', 'o3-mini', 'deepseek-r1', 'kimi-k2.7-code']:
    cur.execute("SELECT model, channel_id, enabled FROM abilities WHERE model=?", (m,))
    rows = cur.fetchall()
    print(f"{m}: {rows}")

conn.close()
