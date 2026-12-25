import os
import socket
from flask import Flask, request, jsonify
import pymysql

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.getenv("DB_PASS", "")
DB_NAME = os.getenv("DB_NAME", "appdb")
DB_PORT = int(os.getenv("DB_PORT", "3306"))


def get_conn():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        port=DB_PORT,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
        autocommit=True,
    )


def init_db():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    message VARCHAR(255) NOT NULL,
                    served_by VARCHAR(100) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
    finally:
        conn.close()


@app.route("/health")
def health():
    return jsonify({"status": "ok", "host": socket.gethostname()}), 200


@app.route("/", methods=["GET"])
def index():
    try:
        init_db()
        conn = get_conn()
        with conn.cursor() as cur:
            cur.execute("SELECT id, message, served_by, created_at FROM notes ORDER BY id DESC LIMIT 20")
            rows = cur.fetchall()
        conn.close()
        return jsonify({
            "served_by": socket.gethostname(),
            "db_status": "connected",
            "notes": rows,
        }), 200
    except Exception as exc:
        return jsonify({
            "served_by": socket.gethostname(),
            "db_status": "error",
            "error": str(exc),
        }), 500


@app.route("/notes", methods=["POST"])
def add_note():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "message is required"}), 400
    try:
        init_db()
        conn = get_conn()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO notes (message, served_by) VALUES (%s, %s)",
                (message, socket.gethostname()),
            )
        conn.close()
        return jsonify({"status": "created", "message": message, "served_by": socket.gethostname()}), 201
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)