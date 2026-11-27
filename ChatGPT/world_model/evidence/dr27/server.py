"""Local LP block editor. Each acknowledged mutation has a committed SQLite revision."""
import argparse
from contextlib import closing, contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sqlite3
from urllib.parse import parse_qs, urlsplit


HERE = Path(__file__).resolve().parent
PAGE = HERE / "render_r1/out/LP_BLOCK_REVIEW.html"
FIELDS = ("choice", "note", "text")
EMPTY = dict(choice="", note="", text="", revision=0)
MAX_BODY = 256 * 1024
MAX_FIELD = 32_768
HISTORY = """
    CREATE TABLE IF NOT EXISTS history (
        block TEXT NOT NULL,
        revision INTEGER NOT NULL CHECK (revision >= 1),
        choice TEXT NOT NULL,
        note TEXT NOT NULL,
        text TEXT NOT NULL,
        saved_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
        PRIMARY KEY (block, revision)
    )
"""


def default_data_dir():
    repo = HERE.parents[3]
    if repo.parent.name == "worktrees" and repo.parent.parent.name == ".claude":
        repo = repo.parent.parent.parent
    return repo / "LP-review-data"


def load_blocks(page):
    document = page.read_text(encoding="utf-8")
    match = re.search(r'<script id="blockData" type="application/json">(.*?)</script>', document, re.S)
    if not match:
        raise ValueError("The block review page is missing its block records.")
    rows = json.loads(match[1])["blocks"]
    blocks = {row["id"]: row for row in rows}
    if not rows or len(blocks) != len(rows):
        raise ValueError("The block review page must have unique block IDs.")
    return blocks


def load_seed(path, blocks):
    rulings = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"(LP-E\d+) (\d+/\d+) · (.+)", line)
        if not match:
            raise ValueError("The saved export contains an unrecognized ruling.")
        district, block, value = match.groups()
        if block not in blocks or blocks[block]["district"] != district or block in rulings:
            raise ValueError("The saved export has an unknown district/block or duplicate ID.")
        proposed = value == blocks[block]["proposal"]
        rulings[block] = dict(choice="proposed" if proposed else "custom", note="" if proposed else value, text=value)
    return rulings


class Conflict(Exception):
    def __init__(self, entry):
        self.entry = entry


class DraftStore:
    def __init__(self, path, blocks, seed):
        self.path = path
        self.blocks = blocks
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("BEGIN IMMEDIATE")
            db.execute(HISTORY)
            db.execute("CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY)")
            if not db.execute("SELECT 1 FROM metadata WHERE key='export_seed_v1'").fetchone():
                for block, entry in seed.items():
                    if not self.latest(db, block)["revision"]:
                        self.insert(db, block, 1, entry)
                db.execute("INSERT INTO metadata VALUES ('export_seed_v1')")
            db.commit()

    @contextmanager
    def connection(self):
        with closing(sqlite3.connect(self.path, timeout=8, isolation_level=None)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA synchronous=FULL")
            yield db

    @staticmethod
    def latest(db, block):
        row = db.execute(
            "SELECT choice,note,text,revision FROM history WHERE block=? ORDER BY revision DESC LIMIT 1",
            (block,),
        ).fetchone()
        return dict(row) if row else EMPTY.copy()

    @staticmethod
    def insert(db, block, revision, entry):
        db.execute(
            "INSERT INTO history(block,revision,choice,note,text) VALUES (?,?,?,?,?)",
            (block, revision, *(entry[field] for field in FIELDS)),
        )

    def entries(self):
        with self.connection() as db:
            rows = db.execute("""
                SELECT block,choice,note,text,revision FROM history
                JOIN (SELECT block,MAX(revision) AS revision FROM history GROUP BY block)
                USING (block,revision)
            """)
            return {row["block"]: {k: row[k] for k in (*FIELDS, "revision")} for row in rows}

    def history(self, block):
        if block not in self.blocks:
            raise ValueError("Unknown block.")
        with self.connection() as db:
            rows = db.execute("SELECT choice,note,text,revision,saved_at FROM history WHERE block=? ORDER BY revision", (block,))
            return [dict(row) for row in rows]

    def save(self, data):
        if not isinstance(data, dict) or set(data) != {"id", "revision", *FIELDS}:
            raise ValueError("Expected a block ID, prior revision, choice, note and ruling text.")
        block, revision = data["id"], data["revision"]
        if not isinstance(block, str) or block not in self.blocks:
            raise ValueError("Unknown block.")
        if type(revision) is not int or not 0 <= revision < 2**63 - 1:
            raise ValueError("Invalid prior revision.")
        for field in FIELDS:
            value = data[field]
            if not isinstance(value, str) or len(value) > MAX_FIELD:
                raise ValueError(f"Invalid or oversized {field}.")
            value.encode("utf-8")
        if data["choice"] not in ("", "proposed", "custom"):
            raise ValueError("Unknown draft choice.")
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            previous = self.latest(db, block)
            current = previous["revision"]
            # A lost HTTP receipt can be retried against the immediately preceding revision.
            if revision in (current, current - 1) and all(data[k] == previous[k] for k in FIELDS):
                db.commit()
                return previous
            if revision != current:
                raise Conflict(previous)
            self.insert(db, block, current + 1, data)
            db.commit()
            return {**{k: data[k] for k in FIELDS}, "revision": current + 1}


class ReviewHandler(BaseHTTPRequestHandler):
    def reply(self, status, payload, content_type="application/json; charset=utf-8"):
        if not isinstance(payload, bytes):
            payload = json.dumps(payload, ensure_ascii=True).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(payload)

    def local(self, mutation=False):
        host = f"127.0.0.1:{self.server.server_port}"
        if self.headers.get_all("Host") != [host] or (mutation and self.headers.get_all("Origin") != ["http://" + host]):
            self.reply(403, {"error": "Open the editor at its local 127.0.0.1 address."})
            return False
        return True

    def do_GET(self):
        if not self.local():
            return
        try:
            url = urlsplit(self.path)
            if url.path == "/":
                self.reply(200, self.server.page, "text/html; charset=utf-8")
            elif url.path == "/api/drafts":
                self.reply(200, {"entries": self.server.store.entries()})
            elif url.path == "/api/history":
                values = parse_qs(url.query).get("id", [])
                if len(values) != 1:
                    raise ValueError("Specify one block ID.")
                self.reply(200, {"history": self.server.store.history(values[0])})
            else:
                self.reply(404, {"error": "Unknown review resource."})
        except ValueError as exc:
            self.reply(400, {"error": str(exc)})
        except sqlite3.Error:
            self.reply(503, {"error": "The draft database could not be read."})

    def do_POST(self):
        if not self.local(mutation=True):
            return
        if self.path != "/api/drafts":
            return self.reply(404, {"error": "Unknown review resource."})
        if self.headers.get_content_type() != "application/json":
            return self.reply(415, {"error": "A JSON draft is required."})
        try:
            lengths = self.headers.get_all("Content-Length") or []
            if len(lengths) != 1 or not lengths[0].isdigit() or "Transfer-Encoding" in self.headers:
                raise ValueError("A fixed content length is required.")
            size = int(lengths[0])
            if size > MAX_BODY:
                return self.reply(413, {"error": "Draft is too large."})
            entry = self.server.store.save(json.loads(self.rfile.read(size).decode("utf-8")))
        except (ValueError, RecursionError) as exc:
            return self.reply(400, {"error": str(exc)})
        except Conflict as exc:
            return self.reply(409, {"entry": exc.entry, "error": "This block has a newer disk revision."})
        except sqlite3.Error:
            return self.reply(503, {"error": "The draft could not be committed to disk. Retry the save."})
        self.reply(200, {"entry": entry})

    def log_message(self, format, *args):
        # A long-lived local service should not accumulate per-keystroke access logs.
        pass


def serve(data_dir, port, page=PAGE, seed=HERE / "saved_export.txt"):
    blocks = load_blocks(page)
    store = DraftStore(data_dir / "LP_BLOCK_DRAFTS.sqlite3", blocks, load_seed(seed, blocks))
    server = ThreadingHTTPServer(("127.0.0.1", port), ReviewHandler)
    server.store = store
    server.page = page.read_bytes()
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=default_data_dir())
    parser.add_argument("--port", type=int, default=18765)
    parser.add_argument("--page", type=Path, default=PAGE)
    args = parser.parse_args()
    with serve(args.data_dir, args.port, args.page) as app:
        print(f"LP draft editor http://127.0.0.1:{app.server_port}/ | {args.data_dir.resolve()}", flush=True)
        app.serve_forever()
