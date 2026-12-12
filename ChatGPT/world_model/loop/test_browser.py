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
        self.verified_close("C-001")

    def verified_close(self, cid, supported=True):
        (self.root/"surface").write_bytes(b"saved output")
        (self.root/"claims.json").write_text(json.dumps(dict(candidate=cid)))
        (self.root/"verify.json").write_text(json.dumps(dict(candidate=cid,
            claims_sha256=loop.sha256(self.root/"claims.json"),surface_sha256=loop.sha256(self.root/"surface"), passed=True,
            claims_supported=supported, summary="fixture", tokens=3,
            lost_heads=[], parent_heads=[{"head": 1, "first_corridor": 6}], heads=[{"head": 1, "first_corridor": 6}],
            protected_checks={"inherited_bench":{"kind":"minimum","measure":"longest_gentle_m","value":350}},
            measures={"parent":{"longest_gentle_m":350}, "candidate":{"longest_gentle_m":350}})))
        self.run_cli("close",cid,"--root",str(self.root),"--plate","plate.png",
                     "--surface","surface","--claims","claims.json","--verify","verify.json","--seconds","12")

    def controls(self, cid, role, verdict):
        import review_batch
        pairs, answers = {}, {}
        for kind in review_batch.KINDS:
            for reverse in (False, True):
                name = str(len(pairs))
                pairs[name] = [kind, reverse, name]
                expected = dict(real=verdict, identical="same", blur="worse", defect="worse")[kind]
                choice = {"better":"left" if reverse else "right",
                          "worse":"right" if reverse else "left"}.get(expected, expected)
                answers[name] = dict(choice=choice, sha256=name)
        key, response = self.root/"private.json", self.root/"choices.json"
        key.write_text(json.dumps(dict(candidate=cid, role=role, batch=cid+role, pairs=pairs)))
        response.write_text(json.dumps(answers))
        self.run_cli("control", cid, role, str(key), str(response))

    def ranked_review(self,cid,verdict,note,*args):
        key,sheet,review=[self.root/name for name in ("key.json","blind.png","ranking.json")]
        sheet.write_bytes(b"fixture blind sheet")
        order=["parent","candidate"] if verdict=="better" else ["candidate","parent"]
        key.write_text(json.dumps(dict(order=order,sheet_sha256=loop.sha256(sheet))))
        ranking={"better":[["B"],["A"]],"same":[["A","B"]],"cannot_tell":None}[verdict]
        review.write_text(json.dumps(dict(ranking=ranking,observation=note)))
        self.run_cli("visual",cid,"--blind-key",str(key),"--sheet",str(sheet),"--ranking",str(review),*args)

    def goal_reply(self,cid,verdict,disposition,*args):
        if not any(r.get("batch")==cid+"goal" for r in loop.load(self.record).get("controls", [])):
            self.controls(cid,"goal",verdict)
        path=self.root/"goal-reply.json"
        reply=dict(disposition=disposition, visual_verdict=verdict, branch_status="held",
                   bench_status="held", bench_parent_m=350, bench_candidate_m=350)
        path.write_text(json.dumps(reply))
        self.run_cli("goal",cid,"--root",str(self.root),"--reply",str(path),*args)

    def test_failed_live_ticket_still_exposes_its_hash_bound_judged_sheet(self):
        self.open_candidate()
        data = loop.load(self.record)
        data["candidates"][0].update(id="C-008", state="failed", failure="Protected branch lost")
        loop.save(str(self.record), data)
        directory = self.root/"ChatGPT/world_model/evidence/c00810"
        directory.mkdir(parents=True)
        sheet = directory/"main.png"
        sheet.write_bytes(b"exact sheet shown to eyes")
        digest = browser.sha256(sheet.read_bytes()).hexdigest()
        manifest = directory/"DASHBOARD.json"
        manifest.write_text(json.dumps(dict(status="Diagnostic visual review", agents={"visual":{"tokens":23}},
            plates={"main":{"path":"main.png", "sha256":digest, "mapping":"B = parent","decision":"B preferred"},
                    "damaged":{"path":"../../../../outside.png","sha256":digest}})))
        original = self.record.read_bytes()
        review = self.api()["liveReviews"]["C-008"]
        self.assertEqual(review["agents"]["visual"]["tokens"],23)
        self.assertNotIn("url",review["plates"]["damaged"])
        item = review["plates"]["main"]
        self.assertEqual(item["mapping"], "B = parent")
        self.assertEqual(urlopen(self.url+item["url"]).read(), sheet.read_bytes())
        sheet.write_bytes(b"changed after review")
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.url+item["url"])
        self.assertEqual(caught.exception.code,404)
        self.assertEqual(self.record.read_bytes(),original)


    def test_discovers_current_ticket_and_preserves_prior_review(self):
        self.seed_historical_fixture()
        data = loop.load(self.record)
        base = data["candidates"][-1]
        for number in (8, 9):
            cid = f"C-{number:03}"
            data["candidates"].append(dict(base, id=cid))
            directory = self.root / f"ChatGPT/world_model/evidence/c{number:03}11"
            directory.mkdir(parents=True)
            (directory / "DASHBOARD.json").write_text(json.dumps({
                "status": cid, "handoff": {"decision": "Choose the target reach", "private": "omit"}
            }))
        loop.save(str(self.record), data)
        reviews = self.api()["liveReviews"]
        self.assertEqual(set(reviews), {"C-008", "C-009"})
        self.assertEqual(reviews["C-009"]["handoff"], {"decision": "Choose the target reach"})
        self.assertEqual(reviews["C-008"]["status"], "C-008")

    def test_unbound_visual_and_false_protection_leave_registry_untouched(self):
        self.plate()
        self.controls("C-001","visual","worse")
        key,sheet,review=[self.root/name for name in ("key.json","blind.png","ranking.json")]
        sheet.write_bytes(b"first sheet")
        key.write_text(json.dumps(dict(order=["parent","candidate"],sheet_sha256=loop.sha256(sheet))))
        review.write_text(json.dumps(dict(ranking=[["A"],["B"]],observation="[A] has better walls.")))
        sheet.write_bytes(b"another sheet")
        before=self.record.read_bytes()
        with self.assertRaisesRegex(SystemExit,"does not match"):
            self.run_cli("visual","C-001","--blind-key",str(key),"--sheet",str(sheet),"--ranking",str(review))
        self.assertEqual(self.record.read_bytes(),before)
        sheet.write_bytes(b"first sheet")
        self.run_cli("visual","C-001","--blind-key",str(key),"--sheet",str(sheet),"--ranking",str(review))
        observed=loop.load(self.record)["candidates"][0]["visual"]
        self.assertEqual((observed["verdict"],observed["note"]),("worse","parent has better walls."))
        self.controls("C-001","goal","better")
        before=self.record.read_bytes()
        with self.assertRaisesRegex(SystemExit,"visual_verdict"):
            self.goal_reply("C-001","better","revise")
        self.assertEqual(self.record.read_bytes(),before)

    def test_grounded_visual_tie_is_revised_without_author_escalation(self):
        self.plate()
        self.controls("C-001","visual","same")
        self.ranked_review("C-001","same","Equal ledges")
        self.goal_reply("C-001","same","unsure")
        result=self.api()
        self.assertEqual(result["candidates"][0]["goal"]["disposition"],"revise")
        self.assertEqual(result["summary"]["awaiting_author"],[])

    def seed_historical_fixture(self):
        verdicts = ["better", "same", "accept", "same", "accept", "same", "better"]
        candidates = [
            dict(id=f"C-{i:03}", lane="canyon", state="plate", checks="pass",
                 opened="2026-12-09 10:00", closed="2026-12-09 10:01",
                 defect="fixture", change="fixture", parent=f"C-{i-1:03}" if i > 1 else "",
                 author=dict(verdict=verdict))
            for i, verdict in enumerate(verdicts, 1)]
        loop.save(str(self.record), dict(candidates=candidates, releases=[], window="fixture",
                                         review_installation_pending=True))

    def test_historical_copy_review_chain(self):
        self.seed_historical_fixture()
        original=loop.load(self.record)["candidates"]
        self.assertEqual(len(original),7)
        self.run_cli("release","--candidates","12","--seconds","500","--words","synthetic fixture only","--approved-reference","fixture","--go-live-words","fixture","--review-tokens","500","--review-tokens-each","100")
        (self.root/"plate.png").write_bytes(b"fixture")
        def start(prev=None):
            self.run_cli("open","--lane","canyon","--change","fixture",
                         *(["--revise",prev] if prev else ["--defect","fixture"]))
        start()
        self.verified_close("C-008",False)
        self.assertEqual(self.api()["summary"]["false_reports"],1)
        for i in range(9,12):
            cid=f"C-{i:03d}"
            start(f"C-{i-1:03d}" if i>9 else None)
            self.verified_close(cid)
            self.assertEqual(self.api()["summary"]["awaiting_author"],[])
            self.controls(cid,"visual","same")
            self.ranked_review(cid,"same","at center","--tokens","7")
            self.goal_reply(cid,"same","revise",
                         *(["--best","C-010"] if i==11 else []))
        self.assertEqual(self.api()["summary"]["awaiting_author"],["C-010"])
        with self.assertRaises(SystemExit):start("C-011")
        self.run_cli("verdict","C-010","same","fixture answer")
        self.run_cli("clear","--words","synthetic author clears the three-plate stop")
        start()
        self.verified_close("C-012")
        with self.assertRaises(SystemExit):self.ranked_review("C-012","cannot_tell","fog")
        self.controls("C-012","visual","cannot_tell")
        self.ranked_review("C-012","cannot_tell","fog")
        self.goal_reply("C-012","cannot_tell","unsure")
        self.assertEqual(self.api()["summary"]["awaiting_author"],["C-012"])
        self.run_cli("verdict","C-012","better","fixture")
        self.assertEqual(loop.anchor(loop.load(self.record),"baseline"),"C-005")
        start()
        self.verified_close("C-013")
        self.controls("C-013","visual","better")
        self.ranked_review("C-013","better","[B] floor visible")
        with self.assertRaises(SystemExit):self.run_cli("goal","C-013","pass","bench held")
        self.goal_reply("C-013","better","pass")
        doc=loop.load(self.record)
        self.assertEqual((doc["baseline"],doc["candidates"][:7]),("C-013",original))
        self.assertEqual(self.api()["summary"]["awaiting_author"],["C-013"])

    def test_second_false_report_stops_and_go_live_gate(self):
        self.open_candidate()
        (self.root/"plate.png").write_bytes(b"p")
        for cid in ["C-001","C-002"]:
            if cid=="C-002":
                self.run_cli("open","--lane","canyon","--defect","f","--change","t")
            self.verified_close(cid,False)
        self.assertTrue(any("Two false reports" in s for s in self.api()["stops"]))
        with self.assertRaises(SystemExit):self.run_cli("open","--lane","plain","--defect","f","--change","t")
        self.seed_historical_fixture()
        with self.assertRaises(SystemExit):self.run_cli("release","--candidates","1","--seconds","2","--words","fixture")
        self.assertEqual(len(loop.load(self.record)["candidates"]),7)

    def test_cap_and_stale_claims(self):
        self.open_candidate()
        (self.root/"plate.png").write_bytes(b"p")
        self.verified_close("C-001")
        doc=loop.load(self.record)
        doc["releases"][-1]["review_tokens_each"]=3
        loop.save(str(self.record),doc)
        self.assertTrue(any("token cap" in s for s in self.api()["stops"]))
        with self.assertRaises(SystemExit):self.run_cli("visual","C-001","better","fixture")
        doc["candidates"][0]["state"]="open"
        loop.save(str(self.record),doc)
        (self.root/"claims.json").write_text('{"candidate":"C-001","changed":"replacement"}')
        with self.assertRaisesRegex(SystemExit,"claim sheet"):
            self.run_cli("close","C-001","--root",str(self.root),"--plate","plate.png","--seconds","0",
                         "--surface","surface","--claims","claims.json","--verify","verify.json")
        self.assertEqual(loop.load(self.record)["candidates"][0]["state"],"open")

    def test_shadow_feed_fresh_on_poll_without_exposing_private_fields(self):
        self.assertIsNone(self.api()["replay"])
        path = self.root / "ChatGPT/world_model/loop/shadow_replay/PUBLIC.json"
        path.parent.mkdir(parents=True)
        path.write_text("{")
        self.assertEqual(self.api()["replay"]["summary"]["status"], "Telemetry unavailable")
        agent = dict(status="running", updated="2026-12-10T12:00Z", tokens=None, secret="PRIVATE")
        feed = dict(tickets={"C-002": dict(agents=dict(verify=agent, hidden="PRIVATE"),
                                          disposition="pending", key="PRIVATE"), "PRIVATE": {}},
                    controls=dict(identical=dict(status="waiting", key="PRIVATE"), hidden="PRIVATE"),
                    summary=dict(status="Replaying", key="PRIVATE"), mapping="PRIVATE")
        path.write_text(json.dumps(feed))
        view = self.api()["replay"]
        self.assertNotIn("PRIVATE", json.dumps(view))
        self.assertEqual(set(view["tickets"]["C-002"]["agents"]), {"verify","visual","goal"})
        self.assertIsNone(view["tickets"]["C-002"]["agents"]["verify"]["tokens"])
        agent.update(status="finished", note="verified", tokens=0)
        path.write_text(json.dumps(feed))
        latest = self.api()["replay"]["tickets"]["C-002"]["agents"]["verify"]
        self.assertEqual((latest["status"],latest["tokens"],latest["note"]), ("finished",0,"verified"))
        self.assertFalse(self.record.exists())

    def test_attribution_uses_separate_feed(self):
        self.assertIsNone(self.api()["attribution"])
        path = self.root / "ChatGPT/world_model/loop/attribution_trial/PUBLIC.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({"tickets":{"C-001":{"disposition":"revise", "private":"SECRET",
                        "agents":{"verify":{"note":"350 to 50 m"}, "goal":{"note":"held"}}}}}))
        api = self.api()
        pair = api["attribution"]["tickets"]["C-001"]
        self.assertEqual(pair["disposition"], "revise")
        self.assertEqual(pair["agents"]["goal"]["note"], "held")
        self.assertEqual(pair["agents"]["verify"]["note"], "350 to 50 m")
        self.assertNotIn("SECRET", json.dumps(api["attribution"]))
        self.assertIsNone(api["trial"])

    def test_trial_pairs_are_independent_allowlisted_and_read_only(self):
        self.assertIsNone(self.api()["trial"])
        path = self.root / "ChatGPT/world_model/loop/progress_trial/PUBLIC.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(dict(tickets={"C-001": dict(agents=dict(
            goal=dict(status="complete",note="Branches retained", key="PRIVATE")
        )), "PRIVATE": {}}, mapping="PRIVATE")))
        api = self.api()
        self.assertEqual(list(api["trial"]["tickets"]), ["C-001"])
        self.assertNotIn("PRIVATE", json.dumps(api["trial"]))
        self.assertIsNone(api["replay"])
        self.assertFalse(api["candidates"])
        self.assertFalse(self.record.exists())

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
