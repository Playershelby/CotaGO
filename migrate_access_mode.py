"""
Migração para adicionar coluna access_mode na tabela Usuario e popular valores iniciais.
Regras iniciais:
- agencia_enabled = 1  -> access_mode = 'AGENCIA'
- agencia_enabled = 0  -> access_mode = 'COTADOR'

Depois, usuários que podem ambos os modos podem ser ajustados para 'AMBOS'.
Executar uma vez: python migrate_access_mode.py
"""

import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'user.db')


def migrate_access_mode():
    if not os.path.exists(DB_PATH):
        print(f"Erro: banco não encontrado em {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # 1) Cria coluna se não existir
    cur.execute("PRAGMA table_info(Usuario)")
    cols = [c[1] for c in cur.fetchall()]

    if 'access_mode' not in cols:
        cur.execute("ALTER TABLE Usuario ADD COLUMN access_mode VARCHAR(20) DEFAULT 'COTADOR'")
        print('[OK] Coluna access_mode adicionada.')
    else:
        print('[OK] Coluna access_mode já existe.')

    # 2) Normaliza dados existentes
    cur.execute("""
        UPDATE Usuario
        SET access_mode = CASE
            WHEN agencia_enabled = 1 THEN 'AGENCIA'
            ELSE 'COTADOR'
        END
        WHERE access_mode IS NULL OR access_mode = '' OR access_mode = 'COTADOR'
    """)
    print('[OK] Registros existentes inicializados/normalizados.')

    conn.commit()
    conn.close()
    print('Migração concluída com sucesso.')


if __name__ == '__main__':
    migrate_access_mode()
