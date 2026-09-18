import os
import time

import psycopg2
import redis
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# --- Configuração via variáveis de ambiente ---
DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("DB_NAME", "appdb")
DB_USER = os.getenv("DB_USER", "appuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "apppassword")
REDIS_HOST = os.getenv("REDIS_HOST", "cache")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))


def get_db_connection(retries=10, delay=2):
    """Tenta conectar ao Postgres com retries (útil no boot do compose)."""
    last_error = None
    for attempt in range(retries):
        try:
            conn = psycopg2.connect(
                host=DB_HOST, dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD
            )
            return conn
        except psycopg2.OperationalError as e:
            last_error = e
            time.sleep(delay)
    raise last_error


def get_redis_client():
    return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id SERIAL PRIMARY KEY,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        );
        """
    )
    conn.commit()
    cur.close()
    conn.close()


@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/visits")
def visits():
    """Exemplo simples usando Redis como cache/contador."""
    r = get_redis_client()
    count = r.incr("visit_counter")
    return jsonify({"visits": count})


@app.route("/api/messages", methods=["GET"])
def get_messages():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, content, created_at FROM messages ORDER BY id DESC LIMIT 20;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    messages = [
        {"id": row[0], "content": row[1], "created_at": row[2].isoformat()}
        for row in rows
    ]
    return jsonify(messages)


@app.route("/api/messages/<string:content>", methods=["POST"])
def create_message(content):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO messages (content) VALUES (%s);", (content,))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"status": "created", "content": content}), 201


# Executado na importação do módulo: o gunicorn (produção) não roda o bloco
# __main__, então o schema precisa ser garantido aqui.
init_db()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=os.getenv("FLASK_DEBUG", "0") == "1")
