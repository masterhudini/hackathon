import json
import os
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from db import DB_PATH, connect, init_db

ROOT = os.path.dirname(__file__)
PUBLIC = os.path.join(ROOT, "public")

TABLES = {
    "artifacts": ("artifacts", ["title", "type", "owner", "url", "notes"]),
    "costs": ("costs", ["label", "provider", "input_tokens", "output_tokens", "amount", "currency"]),
    "quality": ("quality_checks", ["name", "category", "status", "evidence"]),
    "insights": ("insights", ["kind", "text", "impact"]),
    "demo-script": ("demo_steps", ["position", "title", "speaker", "script", "duration_seconds"]),
}

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC, **kwargs)

    def log_message(self, fmt, *args):
        if os.environ.get("HACKATHON_QUIET") != "1":
            super().log_message(fmt, *args)

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if not length:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self.send_json({"status": "ok", "database": DB_PATH})
        if path == "/api/summary":
            return self.send_json(summary())
        if path == "/api/sections":
            return self.send_json(get_sections())
        m = re.fullmatch(r"/api/(artifacts|costs|quality|insights|demo-script)", path)
        if m:
            return self.send_json(list_table(m.group(1)))
        if path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        m = re.fullmatch(r"/api/(artifacts|costs|quality|insights|demo-script)", path)
        if m:
            return self.send_json(create_row(m.group(1), self.read_json()), 201)
        return self.send_json({"error": "Not found"}, 404)

    def do_PUT(self):
        path = urlparse(self.path).path
        m = re.fullmatch(r"/api/answers/(\d+)", path)
        if m:
            payload = self.read_json()
            return self.send_json(update_answer(int(m.group(1)), payload))
        return self.send_json({"error": "Not found"}, 404)

    def do_DELETE(self):
        path = urlparse(self.path).path
        m = re.fullmatch(r"/api/(artifacts|costs|quality|insights|demo-script)/(\d+)", path)
        if m:
            delete_row(m.group(1), int(m.group(2)))
            return self.send_json({"deleted": True})
        return self.send_json({"error": "Not found"}, 404)

def rows(cur):
    return [dict(r) for r in cur.fetchall()]

def get_sections():
    with connect() as conn:
        sections = rows(conn.execute("SELECT * FROM sections ORDER BY position"))
        for section in sections:
            section["questions"] = rows(conn.execute(
                "SELECT * FROM questions WHERE section_id=? ORDER BY position", (section["id"],)
            ))
        return sections

def list_table(kind):
    table, _ = TABLES[kind]
    order = "position" if kind == "demo-script" else "id"
    with connect() as conn:
        return rows(conn.execute(f"SELECT * FROM {table} ORDER BY {order}"))

def create_row(kind, payload):
    table, fields = TABLES[kind]
    if kind == "artifacts":
        from datetime import UTC, datetime
        payload.setdefault("created_at", datetime.now(UTC).isoformat())
        fields = fields + ["created_at"]
    values = [payload.get(f, 0 if f in {"input_tokens", "output_tokens", "position", "duration_seconds"} else "") for f in fields]
    placeholders = ",".join("?" for _ in fields)
    with connect() as conn:
        cur = conn.execute(f"INSERT INTO {table}({','.join(fields)}) VALUES({placeholders})", values)
        return dict(conn.execute(f"SELECT * FROM {table} WHERE id=?", (cur.lastrowid,)).fetchone())

def update_answer(question_id, payload):
    answer = payload.get("answer", "")
    status = payload.get("status", "answered" if answer.strip() else "todo")
    with connect() as conn:
        conn.execute("UPDATE questions SET answer=?, status=? WHERE id=?", (answer, status, question_id))
        row = conn.execute("SELECT * FROM questions WHERE id=?", (question_id,)).fetchone()
        if not row:
            return {"error": "Question not found"}
        return dict(row)

def delete_row(kind, row_id):
    table, _ = TABLES[kind]
    with connect() as conn:
        conn.execute(f"DELETE FROM {table} WHERE id=?", (row_id,))

def summary():
    with connect() as conn:
        total = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        answered = conn.execute("SELECT COUNT(*) FROM questions WHERE status='answered'").fetchone()[0]
        costs = conn.execute("SELECT COALESCE(SUM(amount),0), COALESCE(SUM(input_tokens),0), COALESCE(SUM(output_tokens),0) FROM costs").fetchone()
        quality = rows(conn.execute("SELECT status, COUNT(*) count FROM quality_checks GROUP BY status"))
        return {
            "questions_total": total,
            "questions_answered": answered,
            "completion_percent": round((answered / total) * 100) if total else 0,
            "total_cost": costs[0],
            "input_tokens": costs[1],
            "output_tokens": costs[2],
            "quality_by_status": quality,
        }

def run(host="0.0.0.0", port=8000):
    init_db()
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Hackathon Presentation Studio: http://{host}:{port}")
    server.serve_forever()

if __name__ == "__main__":
    run(port=int(os.environ.get("PORT", "8000")))
