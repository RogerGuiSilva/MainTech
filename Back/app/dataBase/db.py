import os
import sqlite3

from flask import g, has_app_context

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Caminho padrão: Back/app/dataBase/app.db (pode ser trocado por MAINTECH_DB_PATH)
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "dataBase", "app.db")


def get_db_path():
    return os.environ.get("MAINTECH_DB_PATH") or DEFAULT_DB_PATH


def get_connection():
    db_path = get_db_path()
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")

    # Dentro de uma requisição, garante o fechamento mesmo se ocorrer erro.
    if has_app_context():
        if "db_conns" not in g:
            g.db_conns = []
        g.db_conns.append(conn)

    return conn


def close_connections(exception=None):
    """Registrada em teardown_appcontext. close() é idempotente."""
    for conn in g.pop("db_conns", []):
        try:
            conn.close()
        except sqlite3.Error:
            pass


def init_db():
    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS equipamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                setor TEXT NOT NULL,
                tipo TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS maquinas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                setor TEXT NOT NULL,
                tipo TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS falhas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao TEXT NOT NULL,
                tipo TEXT NOT NULL,
                gravidade TEXT NOT NULL,
                data_ocorrencia TEXT NOT NULL,
                status TEXT NOT NULL,
                maquina_id INTEGER,
                equipamento_id INTEGER,
                FOREIGN KEY (maquina_id) REFERENCES maquinas(id),
                FOREIGN KEY (equipamento_id) REFERENCES equipamentos(id)
            )
        """)

        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("Banco inicializado com sucesso")
