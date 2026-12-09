"""Integration checks with an isolated candidate record. No terrain runs."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import browser
import loop


class BrowserReview(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.record = self.root/"CANDIDATES.json"
        self.app = browser.server(self.root, self.record, 0)
        self.url = f"http://127.0.0.1:{self.app.server_port}"
        thread = Thread(target=self.app.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.app.server_close)
        self.addCleanup(self.app.shutdown)

    def api(self):
        return json.loads(urlopen(self.url+"/api").read())

    def write_verdict(self, row, verdict, headers=None):
        body = dict(id=row["id"], revision=row["revision"], verdict=verdict, note="Fixture review")
        headers = headers if headers is not None else {"Origin":self.url,"X-Review-Key":self.api()["token"]}
        return urlopen(Request(self.url+"/verdict", json.dumps(body).encode(), headers=headers)).status

    def run_cli(self,*args):
        loop.main([str(self.record),*args])

    def open_candidate(self):
        self.run_cli("release","--candidates","5","--seconds","4500","--words","fixture")
        self.run_cli("open","--lane","canyon","--defect","fixture defect","--change","fixture change")

    def plate(self):
        self.open_candidate()
        (self.root/"plate.png").write_bytes(b"fixture bytes")
        self.run_cli("close","C-001","--plate","plate.png","--seconds","12","--checks","pass")

    def test_empty_and_static(self):
        self.assertFalse(self.api()["candidates"])
        self.assertFalse(self.record.exists())
        for route in ("/","/review.js","/review.css"):
            self.assertEqual(urlopen(self.url+route).status,200)

    def test_progress_and_estimate(self):
        self.open_candidate()
        self.run_cli("progress","C-001","45","--eta","2026-12-10T14:30")
        row=self.api()["candidates"][0]
        self.assertEqual((row["percent"],row["eta"]),(45,"2026-12-10T14:30"))
        with self.assertRaises(HTTPError) as e:self.write_verdict(row,"accept")
        self.assertEqual(e.exception.code,409)

    def test_review_roundtrip_and_stale_review(self):
        self.plate()
        row=self.api()["candidates"][0]
        self.assertEqual(row["percent"],100)
        self.assertEqual(urlopen(self.url+"/plate/C-001").read(),b"fixture bytes")
        self.assertEqual(self.write_verdict(row,"worse"),200)
        with self.assertRaises(HTTPError) as e:self.write_verdict(row,"accept")
        self.assertEqual(e.exception.code,409)
        self.assertEqual(self.write_verdict(self.api()["candidates"][0],"accept"),200)
        self.assertEqual(loop.load(self.record)["candidates"][0]["author"]["verdict"],"accept")

    def test_origin_and_missing_artifact(self):
        self.plate()
        row=self.api()["candidates"][0]
        with self.assertRaises(HTTPError) as e:self.write_verdict(row,"accept",{"Origin":"https://example.invalid"})
        self.assertEqual(e.exception.code,403)
        self.assertIsNone(browser.artifact(self.root,dict(state="plate",checks="pass",plate=str(Path(__file__).resolve()))))
        (self.root/"plate.png").rename(self.root/"moved.png")
        with self.assertRaises(HTTPError) as e:self.write_verdict(row,"accept")
        self.assertEqual(e.exception.code,409)
        self.assertFalse(self.api()["candidates"][0]["image"])

    def test_failed_diagnostic_is_visible_but_cannot_receive_verdict(self):
        self.open_candidate()
        self.run_cli("close","C-001","--failed","partial","--seconds","1")
        doc = loop.load(self.record)
        doc["candidates"][0]["diagnostic_plate"] = "partial.png"
        (self.root/"partial.png").write_bytes(b"diagnostic")
        loop.save(str(self.record), doc)
        row = self.api()["candidates"][0]
        self.assertTrue(row["diagnostic"])
        self.assertFalse(row["image"])
        self.assertEqual(urlopen(self.url+"/diagnostic/C-001").read(),b"diagnostic")
        with self.assertRaises(HTTPError) as err: self.write_verdict(row,"accept")
        self.assertEqual(err.exception.code,409)

    def test_cli_preserves_concurrent_updates(self):
        self.open_candidate()
        jobs=[subprocess.Popen([sys.executable,"-B",str(browser.HERE/"loop.py"),str(self.record),
                                "fix","C-001",note]) for note in ("one","two")]
        self.assertEqual([p.wait(timeout=20) for p in jobs],[0,0])
        self.assertCountEqual(loop.load(self.record)["candidates"][0]["fix_notes"],["one","two"])


if __name__=="__main__":
    unittest.main()
