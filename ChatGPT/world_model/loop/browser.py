"""Local author review for the candidate loop. Run directly from any directory."""
import argparse
from datetime import datetime, timedelta
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import secrets
from types import SimpleNamespace
import webbrowser

import loop

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FORMATS = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


def artifact(root, c):
    if c.get("state") != "plate" or c.get("checks") != "pass" or not c.get("plate"):
        return None
    path = (root / c["plate"]).resolve()
    if path.is_relative_to(root) and path.suffix.lower() in FORMATS and path.is_file():
        return path
    return None


def diagnostic(root, c):
    if c.get("state") != "failed" or not c.get("diagnostic_plate"):
        return None
    path = (root / c["diagnostic_plate"]).resolve()
    if path.is_relative_to(root) and path.suffix.lower() in FORMATS and path.is_file():
        return path
    return None


def row(root, c):
    path = artifact(root, c)
    stat = path.stat() if path else None
    revision = sha256(json.dumps([c, stat and (stat.st_size, stat.st_mtime_ns)],
                                 sort_keys=True).encode()).hexdigest()
    start = c["opened"]
    eta = c.get("eta") or (datetime.fromisoformat(start) + timedelta(seconds=loop.RUN_LIMIT)).isoformat()
    return dict(id=c["id"], name=loop.LANE_NAMES[c["lane"]], description=c["defect"],
                change=c["change"], state=c["state"], start=start, eta=eta,
                estimate="Reported ETA" if c.get("eta") else "Estimated finish · run budget",
                end=c.get("closed"), percent=100 if c["state"] == "plate" else c.get("progress", 0),
                author=c.get("author"), critic=c.get("critic"), failure=c.get("failure"),
                round=c.get("round", 1), verify=c.get("verify"), visual=c.get("visual"),
                goal=c.get("goal"), tiebreak=c.get("tiebreak"), revision=revision, diagnostic=bool(diagnostic(root,c)), image=bool(path))


def history(root):
    p = root / "ChatGPT/world_model/harness/QUEUE.json"
    if not p.exists():
        return []
    return [dict(id=t["id"], name=t["title"], description=t.get("hypothesis") or t.get("consuming_step"),
                 state=t["status"], start=t.get("opened_at"), end=t.get("closed_at"),
                 percent=100 if t["status"] == "pass" else 0)
            for t in sorted(json.loads(p.read_bytes())["tickets"],
                            key=lambda t: t.get("closed_at") or "", reverse=True)]


def replay_snapshot(root, directory="shadow_replay"):
    """Only labeled public fields reach the dashboard."""
    def obj(value):
        return value if isinstance(value, dict) else {}
    def fields(value, *names):
        row = obj(value)
        return {k: row[k] for k in names if isinstance(row.get(k), str)}
    trial = directory in ("progress_trial", "attribution_trial")
    if not trial and directory != "shadow_replay":
        raise ValueError("Unknown review feed")
    path = root / "ChatGPT/world_model/loop" / directory / "PUBLIC.json"
    try:
        data = json.loads(path.read_bytes())
        if not isinstance(obj(data).get("tickets"), dict):
            raise ValueError("Invalid replay feed")
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        return dict(tickets={}, controls={}, summary={"status": "Telemetry unavailable"})
    tickets = {}
    for cid, ticket in data["tickets"].items():
        if not re.fullmatch(r"C-[0-9]{3}" if trial else r"C-00[2-7]", cid):
            continue
        agents = {}
        for role in ("verify", "visual", "goal"):
            agent = obj(obj(obj(ticket).get("agents")).get(role))
            stats = fields(agent, "status", "note", "updated")
            n = agent.get("tokens")
            stats["tokens"] = n if type(n) is int and n >= 0 else None
            agents[role] = stats
        tickets[cid] = dict(fields(ticket, "disposition"), agents=agents)
    controls = obj(data.get("controls"))
    return dict(tickets=tickets, summary=fields(data.get("summary"), "status", "note"),
                controls={k: fields(controls[k], "status", "note")
                          for k in ("identical", "damaged") if k in controls})


REVIEW_IMAGES = ("main", "identical", "damaged", "comparison", "profile")


def live_review(root, ticket, image_request=None):
    """Expose the published review fields. Serve the exact bytes bound to a plate URL."""
    if not re.fullmatch(r"C-[0-9]{3}", ticket):
        return None
    evidence = root / "ChatGPT/world_model/evidence"
    matches = list(evidence.glob(f"c{ticket[2:]}[0-9][0-9]/DASHBOARD.json"))
    if len(matches) != 1:
        return None
    manifest_path = matches[0].resolve()
    directory = matches[0].parent.resolve()
    if not directory.is_relative_to(root) or manifest_path.parent != directory:
        return None
    try:
        manifest = json.loads(manifest_path.read_bytes())
    except (FileNotFoundError, ValueError, OSError):
        return None
    if not isinstance(manifest, dict):
        return None

    def strings(record, keys):
        return {key: record[key] for key in keys if isinstance(record.get(key), str)}

    plates = {}
    for name in REVIEW_IMAGES:
        entry = manifest.get("plates", {}).get(name) if isinstance(manifest.get("plates"), dict) else None
        if not isinstance(entry, dict):
            continue
        info = strings(entry, ("mapping", "decision", "note"))
        digest, relative = entry.get("sha256"), entry.get("path")
        if isinstance(digest, str) and re.fullmatch("[a-f0-9]{64}", digest) and isinstance(relative, str):
            path = (directory / relative).resolve()
            if path.is_relative_to(directory) and path.suffix.lower() == ".png" and path.is_file():
                info["url"] = f"/review-plate/{ticket}/{name}/{digest}"
                if image_request == (name, digest):
                    blob = path.read_bytes()
                    return blob if sha256(blob).hexdigest() == digest else None
        plates[name] = info
    if image_request is not None:
        return None
    agents = {}
    for role in ("verify", "visual", "goal"):
        agent = manifest.get("agents", {}).get(role) if isinstance(manifest.get("agents"), dict) else None
        if not isinstance(agent, dict):
            agent = {}
        info = strings(agent, ("status", "note", "updated"))
        count = agent.get("tokens")
        info["tokens"] = count if type(count) is int and count >= 0 else None
        agents[role] = info
    result = {**strings(manifest, ("status", "note")), "agents": agents, "plates": plates}
    if isinstance(manifest.get("handoff"), dict):
        result["handoff"] = strings(manifest["handoff"], ("summary", "stalled", "decision", "recommendation", "resolution"))
    return result



def server(root=ROOT, record=HERE / "CANDIDATES.json", port=8765):
    token = secrets.token_urlsafe()
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, value, mime="application/json"):
            if mime == "application/json":
                value = json.dumps(value).encode()
            self.send_response(status)
            for k, v in {"Content-Type": mime, "Content-Length": str(len(value)),
                         "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
                         "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'"} .items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(value)

        def host_ok(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

        def do_GET(self):
            if not self.host_ok():
                return self.reply(403, {})
            route = self.path.split("?")[0]
            static = {"/": ("review.html", "text/html; charset=utf-8"),
                      "/review.js": ("review.js", "text/javascript; charset=utf-8"),
                      "/review.css": ("review.css", "text/css")}
            for plate in ("first", "second", "first-review", "second-review", "first-draft-review", "feeder", "feeder-northwest", "feeder-northeast", "offset-review", "offset-comparison", "hollow-review", "hollow-comparison", "reach-review", "reach-comparison"):
                static[f"/side-canyon/{plate}.png"] = (f"side_canyon/{plate}.png", "image/png")
            try:
                if route in static:
                    name, mime = static[route]
                    return self.reply(200, (HERE/name).read_bytes(), mime)
                data = loop.load(record)
                if route == "/api":
                    return self.reply(200, dict(workspace=str(HERE), token=token,
                                                workingBaseline=loop.anchor(data, "baseline"), visualAnchor=loop.anchor(data, "anchor"),
                                                candidates=[row(root,c) for c in reversed(data["candidates"])],
                                                liveReviews={c["id"]: value for c in data["candidates"] if (value := live_review(root,c["id"])) is not None}, replay=replay_snapshot(root), trial=replay_snapshot(root, "progress_trial"),
                                                attribution=replay_snapshot(root, "attribution_trial"), history=history(root), summary=loop.summary(data), stops=loop.stops(data), window=data.get("window")))
                matched = re.fullmatch(r"/review-plate/(C-\d{3})/([a-z]+)/([0-9a-f]{64})", route)
                if matched and any(c["id"] == matched[1] for c in data["candidates"]):
                    blob = live_review(root, matched[1], (matched[2], matched[3]))
                    if blob is not None:
                        return self.reply(200, blob, "image/png")
                if re.fullmatch(r"/(plate|diagnostic)/C-\d+", route):
                    c = next((c for c in data["candidates"] if c["id"] == route.split("/")[-1]), {})
                    path = diagnostic(root,c) if route.startswith("/diagnostic/") else artifact(root,c)
                    if path:
                        return self.reply(200, path.read_bytes(), FORMATS[path.suffix.lower()])
                return self.reply(404, {})
            except (ValueError, KeyError, OSError):
                return self.reply(503, {"error": "Could not read the harness record."})

        def do_POST(self):
            if (not self.host_ok() or self.headers.get("Origin") != "http://" + self.headers["Host"]
                    or self.headers.get("X-Review-Key") != token):
                return self.reply(403, {})
            if self.path != "/verdict":
                return self.reply(404, {})
            try:
                n = int(self.headers.get("Content-Length", 0))
                if not 0 < n <= 8192:
                    return self.reply(400, {})
                v = json.loads(self.rfile.read(n))
                if v["verdict"] not in loop.VERDICTS or not isinstance(v["note"], str) or len(v["note"]) > 1000:
                    return self.reply(400, {})
                with loop.writer(record):
                    data = loop.load(record)
                    c = next((c for c in data["candidates"] if c["id"] == v["id"]), None)
                    if not c or not artifact(root, c) or row(root,c)["revision"] != v["revision"]:
                        return self.reply(409, {"error":"The item changed. Reopen it before reviewing."})
                    loop.cmd_judge(data, SimpleNamespace(**v), "author")
                    loop.save(str(record), data)
                return self.reply(200, {"saved": True})
            except (ValueError, KeyError, TypeError):
                return self.reply(400, {})
            except OSError:
                return self.reply(503, {"error":"Could not save. Your verdict was not confirmed."})

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args()
    with server(port=args.port) as app:
        url = f"http://127.0.0.1:{app.server_port}/"
        print(url, flush=True)
        if args.open:
            webbrowser.open(url)
        app.serve_forever()
