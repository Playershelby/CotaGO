"""
Migration script: creates new tables after model updates.
Run once: python migrate_db.py
"""
import sqlite3

DB_PATH = 'instance/user.db'

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 2. Add columns to Usuario table
try:
    cursor.execute('ALTER TABLE Usuario ADD COLUMN xp INTEGER DEFAULT 0')
    print('[OK] Coluna "xp" adicionada.')
except sqlite3.OperationalError:
    print('[OK] Coluna "xp" já existe.')

try:
    cursor.execute('ALTER TABLE Usuario ADD COLUMN nick VARCHAR(6)')
    print('[OK] Coluna "nick" adicionada.')
except sqlite3.OperationalError:
    print('[OK] Coluna "nick" já existe.')

try:
    cursor.execute('ALTER TABLE Usuario ADD COLUMN level INTEGER DEFAULT 1')
    print('[OK] Coluna "level" adicionada.')
except sqlite3.OperationalError:
    print('[OK] Coluna "level" já existe.')

conn.commit()
conn.close()
print('\nMigração concluída! Pode iniciar o servidor normalmente.')
