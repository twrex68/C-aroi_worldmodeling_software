"""Exercise the real loopback protocol and a private SQLite database, including a restart."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
import http.client
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

import server


class DiskDraftTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "working data"
        self.rows = [{"id": f"20/{column}", "district": "LP-E025", "proposal": f"Proposal {column}"} for column in range(1, 61)]
        self.page = self.root / "LP_BLOCK_REVIEW.html"
        self.page.write_text('<script id="blockData" type="application/json">' + json.dumps({"blocks": self.rows}) + '</script>', encoding="utf-8")
        self.seed = self.root / "saved_export.txt"
        self.seed.write_text("LP-E025 20/60 · Proposal 60\n", encoding="utf-8")

    @contextmanager
    def running(self):
        with server.serve(self.data, 0, self.page, self.seed) as service:
            thread = Thread(target=service.serve_forever, kwargs={"poll_interval": 0.02})
            thread.start()
            try:
                yield service.server_port
            finally:
                service.shutdown()
                thread.join(3)

    def call(self, port, path="/api/drafts", body=None, headers=None):
        headers = {"Origin": f"http://127.0.0.1:{port}", "Content-Type": "application/json", **(headers or {})}
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        try:
            conn.request("GET" if body is None else "POST", path, body=json.dumps(body).encode() if body is not None else None, headers=headers)
            response = conn.getresponse()
            return response.status, json.loads(response.read())
        finally:
            conn.close()

    @staticmethod
    def draft(number, note, revision=0):
        return dict(id=f"20/{number}", choice="custom", note=note, text=note, revision=revision)

    def test_bulk_restart_and_exact_history(self):
        notes = {f"20/{n}": f"Ruling {n} · raised bench\nLower on the west." for n in range(1, 37)}
        with self.running() as port:
            status, body = self.call(port)
            self.assertEqual(status, 200)
            self.assertEqual(body["entries"], {"20/60": dict(choice="proposed", note="", text="Proposal 60", revision=1)})
            requests = [self.draft(n, notes[f"20/{n}"]) for n in range(1, 37)]
            with ThreadPoolExecutor(max_workers=4) as workers:
                results = list(workers.map(lambda draft: self.call(port, body=draft), requests))
            self.assertTrue(all(status == 200 and body["entry"]["revision"] == 1 for status, body in results))
            self.assertEqual(self.call(port, body=requests[0])[1]["entry"]["revision"], 1)
            self.assertEqual(self.call(port, body=self.draft(1, "Revised.", 1))[1]["entry"]["revision"], 2)
            clear = dict(id="20/60", choice="", note="", text="", revision=1)
            self.assertEqual(self.call(port, body=clear)[1]["entry"]["revision"], 2)
        with self.running() as port:
            status, body = self.call(port)
            self.assertEqual(status, 200)
            entries = body["entries"]
            self.assertEqual(len(entries), 37)
            self.assertEqual(entries["20/60"], dict(choice="", note="", text="", revision=2))
            self.assertEqual(entries["20/1"]["note"], "Revised.")
            for block in list(notes)[1:]:
                self.assertEqual(entries[block]["note"], notes[block])
            status, body = self.call(port, path="/api/history?id=20%2F1")
            self.assertEqual(status, 200)
            self.assertEqual([(r["revision"], r["text"]) for r in body["history"]], [(1, notes["20/1"]), (2, "Revised.")])
        with closing(sqlite3.connect(self.data / "LP_BLOCK_DRAFTS.sqlite3")) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(db.execute("SELECT COUNT(*) FROM history").fetchone()[0], 39)

    def test_two_tabs_same_revision_keep_winner_and_return_it_to_other(self):
        requests = [self.draft(4, "Northward slope."), self.draft(4, "Low divides.")]
        with self.running() as port:
            with ThreadPoolExecutor(max_workers=2) as workers:
                receipts = list(workers.map(lambda payload: self.call(port, body=payload), requests))
            self.assertEqual(sorted(status for status, _ in receipts), [200, 409])
            self.assertEqual(receipts[0][1]["entry"], receipts[1][1]["entry"])
            entry = receipts[0][1]["entry"]
            self.assertEqual(self.call(port)[1]["entries"]["20/4"], entry)

    def test_api_rejects_unknown_malformed_or_foreign_writes(self):
        good = self.draft(4, "Keep shore.")
        with self.running() as port:
            for change in ({"id": "XX"}, {"revision": True}, {"choice": []}, {"extra": 1}, {"note": "x" * 33000}):
                self.assertEqual(self.call(port, body=good | change)[0], 400)
            self.assertEqual(self.call(port, body=good, headers={"Origin": "http://example.test"})[0], 403)
            self.assertEqual(self.call(port, body=good, headers={"Host": "example.test"})[0], 403)
            self.assertEqual(self.call(port, body=good, headers={"Content-Type": "text/plain"})[0], 415)
            self.assertEqual(set(self.call(port)[1]["entries"]), {"20/60"})

    def test_failed_commit_produces_no_receipt_and_retry_works(self):
        with self.running() as port:
            path = self.data / "LP_BLOCK_DRAFTS.sqlite3"
            with closing(sqlite3.connect(path, isolation_level=None)) as db:
                db.execute("CREATE TRIGGER fail_save BEFORE INSERT ON history BEGIN SELECT RAISE(FAIL,'test failure'); END")
            self.assertEqual(self.call(port, body=self.draft(4, "West plain."))[0], 503)
            self.assertNotIn("20/4", self.call(port)[1]["entries"])
            with closing(sqlite3.connect(path, isolation_level=None)) as db:
                db.execute("DROP TRIGGER fail_save")
            status, response = self.call(port, body=self.draft(4, "West plain."))
            self.assertEqual((status, response["entry"]["revision"]), (200, 1))


if __name__ == "__main__":
    unittest.main()
