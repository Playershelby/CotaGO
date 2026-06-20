import sqlite3

DB_PATH = 'instance/user.db'

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("UPDATE Usuario SET access_mode='AGENCIA' WHERE username='User Test 2'")
cur.execute("UPDATE Usuario SET access_mode='AMBOS' WHERE username='User Test1'")
conn.commit()

print('Atualizações aplicadas:', conn.total_changes)
for row in cur.execute("SELECT username, access_mode FROM Usuario WHERE username IN ('User Test 2','User Test1') ORDER BY username"):
    print(row)

conn.close()
