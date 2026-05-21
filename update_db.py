import sqlite3
import os

def upgrade():
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'user.db')
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('ALTER TABLE cotacoes ADD COLUMN is_archived BOOLEAN NOT NULL DEFAULT 0')
        conn.commit()
        print("Banco de dados atualizado com sucesso! Coluna is_archived foi adicionada.")
    except sqlite3.OperationalError as e:
        print(f"Aviso: {e} (A coluna ja deve existir).")
    finally:
        conn.close()

if __name__ == '__main__':
    upgrade()
