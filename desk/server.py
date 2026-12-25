"""The Approval Desk web server: python -m desk.server

One page, served from this computer only (127.0.0.1). It uses Python's own web
server, so nothing needs installing. The page talks to the real assistant code.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from assistant import crm

from .approvals import Desk, Run
from .scenarios import SCENARIOS

MAX_MESSAGE = 5000

PAGE = (Path(__file__).parent / "page.html").read_bytes()
HOST, PORT = "127.0.0.1", 8000

desk = Desk()


def run_json(run: Run) -> dict:
    result = run.result
    return {
        "id": run.id,
        "customer_id": run.customer_id,
        "message": run.message,
        "done": run.done,
        "error": run.error,
        "log": result.log if result else [],
        "replies": result.replies if result else [],
        "lookups": [r["company"] for r in result.lookups] if result else [],
        "discounts": result.discounts if result else [],
        "emails": result.emails if result else [],
        "meetings": result.meetings if result else [],
    }


def state() -> dict:
    return {
        "scenarios": [
            {"name": s["name"], "customer_id": s["customer_id"]} for s in SCENARIOS
        ],
        "customers": list(crm.ACCOUNTS),
        "pending": [
            {"id": c.id, "run_id": c.run_id, "tool": c.tool, "args": c.args}
            for c in desk.pending()
        ],
        "runs": [run_json(r) for r in reversed(desk.runs)],
    }


class Handler(BaseHTTPRequestHandler):
    def send(self, status: int, body: bytes, kind: str):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, data, status: int = 200):
        self.send(status, json.dumps(data).encode(), "application/json")

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE, "text/html; charset=utf-8")
        elif self.path == "/api/state":
            self.send_json(state())
        else:
            self.send(404, b"Not found", "text/plain")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self.send_json({"error": "bad request"}, 400)

        if self.path == "/api/run" and isinstance(body.get("scenario"), int):
            index = body["scenario"]
            if not 0 <= index < len(SCENARIOS):
                return self.send_json({"error": "no such scenario"}, 400)
            scenario = SCENARIOS[index]
            run = desk.start(scenario["message"], scenario["customer_id"])
            self.send_json({"run_id": run.id})
        elif self.path == "/api/run" and isinstance(body.get("message"), str):
            customer_id = body.get("customer_id") or None
            if customer_id is not None and customer_id not in crm.ACCOUNTS:
                return self.send_json({"error": "unknown customer"}, 400)
            run = desk.start(body["message"][:MAX_MESSAGE], customer_id)
            self.send_json({"run_id": run.id})

        elif self.path == "/api/decide":
            ok = desk.decide(int(body.get("card_id", 0)), bool(body.get("approve")))
            self.send_json({"ok": ok})
        else:
            self.send_json({"error": "bad request"}, 400)

    def log_message(self, *args):
        pass  # keep the terminal quiet


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Approval Desk is running. Open http://{HOST}:{PORT} in your browser. Ctrl+C stops it.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
