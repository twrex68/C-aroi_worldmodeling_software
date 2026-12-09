"""Candidate loop for LP terrain. One file, standard library only.

The unit of work is a CANDIDATE: one named defect, one change, one bounded run
on a fixed review window, one plate beside the reference. The author's verdict
on the plate is the only measure of progress.

    python loop.py FILE release --candidates 5 --seconds 4500 --words "..."
    python loop.py FILE open --lane canyon --defect "..." --change "..." [--parent C-003]
    python loop.py FILE close C-004 --plate path.png --seconds 412 --checks pass [--tokens 90000]
    python loop.py FILE close C-004 --failed "what actually happened" --seconds 30
    python loop.py FILE critic C-004 better "valley floor now continuous"
    python loop.py FILE verdict C-004 accept "author's words"
    python loop.py FILE card C-005          (the one page a fresh chat reads)
    python loop.py FILE status
    python loop.py FILE board --out BOARD.html [--root REPO_ROOT]

FILE is CANDIDATES.json. It is created by the first release.
"""
import argparse
import datetime
import html
import json
import os
import sys

if __package__:
    from .record_lock import writer
else:
    from record_lock import writer

LANES = ("canyon", "mountain", "plain", "join")
LANE_NAMES = {"canyon": "Canyon and mesa", "mountain": "Mountain and front range",
              "plain": "Hill and plain", "join": "Three families joined"}
VERDICTS = ("accept", "better", "same", "worse")
RUN_LIMIT = 900          # seconds for one candidate run, the standing default
FIX_LIMIT = 2


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def load(path):
    if not os.path.exists(path):
        return {"schema": "lp-candidate-loop-v1", "window": "", "reference": "",
                "releases": [], "candidates": []}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    os.replace(tmp, path)


def find(data, cid):
    for c in data["candidates"]:
        if c["id"] == cid:
            return c
    sys.exit("No candidate " + cid)


def judged(c):
    """The verdict that counts: the author's if given, otherwise the critic's."""
    return (c.get("author") or {}).get("verdict") or (c.get("critic") or {}).get("verdict")


def release_state(data):
    if not data["releases"]:
        return None
    r = data["releases"][-1]
    mine = data["candidates"][r["from_index"]:]
    return {"release": r, "opened": len(mine),
            "seconds": sum(c.get("seconds") or 0 for c in mine)}


def stops(data):
    out = []
    rs = release_state(data)
    if rs is None:
        out.append("No author release is recorded.")
    else:
        r = rs["release"]
        if rs["opened"] >= r["candidates"]:
            out.append("The released batch of %d candidates is used." % r["candidates"])
        if rs["seconds"] >= r["seconds"]:
            out.append("The released %d owner seconds are used." % r["seconds"])
    closed = [c for c in data["candidates"] if c["state"] != "open"]
    if len(closed) >= 2 and all(c["state"] == "failed" for c in closed[-2:]):
        if not any(k.get("after") == closed[-1]["id"] for k in data.get("cleared", [])):
            out.append("Two candidates in a row ended without a plate.")
    for lane in LANES:
        plates = [c for c in closed if c["lane"] == lane and c["state"] == "plate"]
        last = plates[-3:]
        if len(last) == 3 and all(judged(c) in ("same", "worse") for c in last):
            if not any(k.get("after") == last[-1]["id"] for k in data.get("cleared", [])):
                out.append("%s: three plates in a row were not better. The method, "
                           "not the settings, needs the author's direction."
                           % LANE_NAMES[lane])
    return out


def summary(data):
    cs = data["candidates"]
    closed = [c for c in cs if c["state"] != "open"]
    plates = [c for c in closed if c["state"] == "plate"]
    accepted = sorted({c["lane"] for c in plates
                       if (c.get("author") or {}).get("verdict") == "accept"})
    tokens = [c["tokens"] for c in plates if c.get("tokens")]
    first_try = [c for c in closed if c.get("fixes", 0) == 0 and c.get("checks") == "pass"]
    return {
        "opened": len(cs), "closed": len(closed), "plates": len(plates),
        "failed": len(closed) - len(plates),
        "open": [c["id"] for c in cs if c["state"] == "open"],
        "accepted": accepted,
        "better": sum(1 for c in plates if judged(c) in ("better", "accept")),
        "awaiting_author": [c["id"] for c in plates if not c.get("author")],
        "seconds": sum(c.get("seconds") or 0 for c in closed),
        "tokens_per_plate": (sum(tokens) // len(tokens)) if tokens else None,
        "first_try": len(first_try),
        "stops": stops(data), "release": release_state(data),
    }


# ---------------------------------------------------------------- commands

def cmd_release(data, a):
    data["releases"].append({"date": now(), "candidates": a.candidates,
                             "seconds": a.seconds, "words": a.words,
                             "from_index": len(data["candidates"])})
    if a.window:
        data["window"] = a.window
    if a.reference:
        data["reference"] = a.reference
    print("Release recorded: %d candidates, %d owner seconds." % (a.candidates, a.seconds))


def cmd_clear(data, a):
    closed = [c for c in data["candidates"] if c["state"] != "open"]
    if not closed:
        sys.exit("Nothing to clear.")
    data.setdefault("cleared", []).append(
        {"date": now(), "after": closed[-1]["id"], "words": a.words})
    print("Stop cleared after %s on the author's words." % closed[-1]["id"])


def cmd_open(data, a):
    halt = stops(data)
    if halt:
        sys.exit("STOP. " + " ".join(halt))
    if any(c["state"] == "open" and c["lane"] == a.lane for c in data["candidates"]):
        sys.exit("Lane %s already has an open candidate. Close it first." % a.lane)
    if a.parent:
        find(data, a.parent)
    cid = "C-%03d" % (len(data["candidates"]) + 1)
    data["candidates"].append({
        "id": cid, "lane": a.lane, "state": "open", "opened": now(),
        "parent": a.parent or "", "defect": a.defect, "change": a.change,
        "fixes": 0})
    print(cid)


def cmd_fix(data, a):
    c = find(data, a.id)
    if c["state"] != "open":
        sys.exit(a.id + " is closed.")
    if c["fixes"] >= FIX_LIMIT:
        sys.exit("STOP. %s has used its %d fixes. Close it as failed with the "
                 "actual output." % (a.id, FIX_LIMIT))
    c["fixes"] += 1
    c.setdefault("fix_notes", []).append(a.note)
    print("%s fix %d of %d recorded." % (a.id, c["fixes"], FIX_LIMIT))


def cmd_close(data, a):
    c = find(data, a.id)
    if c["state"] != "open":
        sys.exit(a.id + " is already closed.")
    c["closed"] = now()
    c["seconds"] = a.seconds
    if a.tokens is not None:
        c["tokens"] = a.tokens
    if a.failed:
        c["state"] = "failed"
        c["failure"] = a.failed
        if getattr(a, "diagnostic", None):
            c["diagnostic_plate"] = a.diagnostic.replace(chr(92), "/")
    else:
        if not a.plate or a.checks != "pass":
            sys.exit("A plate close needs --plate and --checks pass. A run whose "
                     "checks fail is closed with --failed and the failing check.")
        c["state"] = "plate"
        c["plate"] = a.plate.replace("\\", "/")
        c["checks"] = "pass"
    print("%s closed as %s." % (a.id, c["state"]))
    for s in stops(data):
        print("STOP. " + s)


def cmd_judge(data, a, who):
    c = find(data, a.id)
    if c["state"] != "plate":
        sys.exit(a.id + " has no plate to judge.")
    if who == "critic" and a.verdict == "accept":
        sys.exit("Only the author accepts.")
    c[who] = {"verdict": a.verdict, "note": a.note, "date": now()}
    print("%s %s: %s" % (a.id, who, a.verdict))
    for s in stops(data):
        print("STOP. " + s)


def cmd_card(data, a):
    c = find(data, a.id)
    lane = [x for x in data["candidates"] if x["lane"] == c["lane"] and x["id"] != c["id"]
            and x["state"] != "open"][-3:]
    print("CANDIDATE %s   lane: %s" % (c["id"], LANE_NAMES[c["lane"]]))
    print("Window: " + (data.get("window") or "not set"))
    print("Reference: " + (data.get("reference") or "not set"))
    print("Start from: " + (c["parent"] or "the lane's registered starting surface"))
    print("Defect to remove: " + c["defect"])
    print("The one change: " + c["change"])
    print("Bound: one run of at most %d s, %d fixes, then close." % (RUN_LIMIT, FIX_LIMIT))
    print("Done means: plate at the reference's scale and lighting, fixed checks pass.")
    print("Last results in this lane:")
    for x in lane:
        if x["state"] == "failed":
            print("  %s FAILED: %s" % (x["id"], x.get("failure", "")))
        else:
            j = x.get("author") or x.get("critic") or {}
            print("  %s %s: %s | %s" % (x["id"], j.get("verdict", "not judged"),
                                        x["change"], j.get("note", "")))
    if not lane:
        print("  none")


def text_status(data):
    s = summary(data)
    lines = ["Families with approved progress  %d of 4   (%s)" % (len(s["accepted"]),
             ", ".join(LANE_NAMES[x] for x in s["accepted"]) or "none"),
             "Candidates         %d opened, %d plates, %d failed, %d open"
             % (s["opened"], s["plates"], s["failed"], len(s["open"])),
             "Judged better      %d of %d plates" % (s["better"], s["plates"]),
             "Waiting for you    %s" % (", ".join(s["awaiting_author"]) or "nothing"),
             "Cost               %.0f owner seconds; %s new tokens per plate"
             % (s["seconds"], "{:,}".format(s["tokens_per_plate"])
                if s["tokens_per_plate"] else "no reading")]
    if s["release"]:
        r = s["release"]
        lines.append("Release            %d of %d candidates, %.0f of %d seconds"
                     % (r["opened"], r["release"]["candidates"], r["seconds"],
                        r["release"]["seconds"]))
    lines += ["STOP               " + x for x in s["stops"]]
    return "\n".join(lines)


CSS = """
:root{--bg:#fff;--fg:#1c2024;--mut:#5b6570;--line:#d9dee3;--card:#f6f7f9;
--good:#0a7d1c;--bad:#c22f30;--warn:#9a6a00;--blue:#1f6fd1}
@media(prefers-color-scheme:dark){:root{--bg:#15181b;--fg:#e8eaed;--mut:#a3acb5;
--line:#353b42;--card:#1e2226;--good:#3fce57;--bad:#f06a6b;--warn:#f0b63a;--blue:#6aa9f2}}
body{font:15px/1.45 system-ui,Segoe UI,sans-serif;background:var(--bg);color:var(--fg);
margin:0;padding:20px 28px}
h1{font-size:20px;margin:0 0 2px}h2{font-size:16px;margin:26px 0 8px}
.sub{color:var(--mut);margin:0 0 16px}
.tiles{display:flex;flex-wrap:wrap;gap:12px}
.tile{background:var(--card);border:1px solid var(--line);border-radius:8px;
padding:10px 14px;min-width:150px}
.tile b{display:block;font-size:24px}.tile span{color:var(--mut);font-size:13px}
.stop{border-left:4px solid var(--bad);background:var(--card);padding:8px 12px;margin:10px 0}
.strip{display:flex;gap:12px;overflow-x:auto;padding-bottom:6px}
.cand{flex:0 0 270px;border:1px solid var(--line);border-radius:8px;background:var(--card);
padding:8px}
.cand img,.cand .none{width:100%;height:170px;object-fit:cover;border-radius:5px;
background:var(--line);display:flex;align-items:center;justify-content:center;
color:var(--mut);font-size:13px}
.cand p{margin:6px 0 0;font-size:13px}.cand .id{font-weight:600;font-size:14px}
.v{font-weight:600}.accept,.better{color:var(--good)}.worse,.failed{color:var(--bad)}
.same,.wait{color:var(--warn)}.open{color:var(--blue)}
.seg{display:flex;gap:4px;margin:4px 0 2px}.seg i{flex:1;height:10px;border-radius:3px;
background:var(--line)}.seg i.on{background:var(--good)}
"""


def badge(c):
    if c["state"] == "open":
        return "<span class='v open'>&#9654; running</span>"
    if c["state"] == "failed":
        return "<span class='v failed'>&#10007; no plate</span>"
    a, k = c.get("author"), c.get("critic")
    if a:
        mark = {"accept": "&#10003;&#10003;", "better": "&#10003;", "same": "=",
                "worse": "&#10007;"}[a["verdict"]]
        return "<span class='v %s'>%s author: %s</span>" % (a["verdict"], mark, a["verdict"])
    if k:
        return "<span class='v wait'>? critic: %s, awaiting you</span>" % k["verdict"]
    return "<span class='v wait'>? awaiting you</span>"


def html_board(data, out_path, root):
    s = summary(data)
    e = html.escape
    out_dir = os.path.dirname(os.path.abspath(out_path))
    h = ["<!doctype html><meta charset='utf-8'><meta http-equiv='refresh' content='60'>",
         "<title>LP terrain candidates</title><style>" + CSS + "</style>",
         "<h1>LP terrain candidates</h1>",
         "<p class='sub'>%s%s &middot; written %s</p>"
         % ("SAMPLE DATA, invented. " if data.get("sample") else "",
            e(data.get("window") or "window not set"), now())]
    for x in s["stops"]:
        h.append("<div class='stop'><b>Stopped.</b> %s</div>" % e(x))
    seg = "".join("<i class='%s'></i>" % ("on" if l in s["accepted"] else "") for l in LANES)
    rel = s["release"]
    h.append("<div class='tiles'>")
    h.append("<div class='tile'><b>%d of 4</b><div class='seg'>%s</div>"
             "<span>forms with approved progress</span></div>" % (len(s["accepted"]), seg))
    h.append("<div class='tile'><b>%d</b><span>plates produced</span></div>" % s["plates"])
    h.append("<div class='tile'><b>%d</b><span>judged better than the one before</span></div>"
             % s["better"])
    h.append("<div class='tile'><b>%d</b><span>plates waiting for your verdict</span></div>"
             % len(s["awaiting_author"]))
    h.append("<div class='tile'><b>%d</b><span>ended without a plate</span></div>" % s["failed"])
    h.append("<div class='tile'><b>%d</b><span>builders working now</span></div>" % len(s["open"]))
    if rel:
        h.append("<div class='tile'><b>%d / %d</b><span>candidates used of your release</span>"
                 "</div>" % (rel["opened"], rel["release"]["candidates"]))
    h.append("<div class='tile'><b>%s</b><span>new tokens per plate</span></div>"
             % ("{:,}".format(s["tokens_per_plate"]) if s["tokens_per_plate"] else "n/a"))
    h.append("</div>")
    for lane in LANES:
        cs = [c for c in data["candidates"] if c["lane"] == lane]
        state = "approved progress" if lane in s["accepted"] else ("%d candidates" % len(cs))
        h.append("<h2>%s <span class='sub'>&middot; %s</span></h2>" % (LANE_NAMES[lane], state))
        if not cs:
            h.append("<p class='sub'>Not started.</p>")
            continue
        h.append("<div class='strip'>")
        for c in reversed(cs):
            picture = c.get("plate") or c.get("diagnostic_plate")
            if picture:
                src = os.path.relpath(os.path.join(root, picture), out_dir).replace("\\", "/")
                pic = ("<a href='%s'><img src='%s' alt='plate %s'></a>" % (e(src), e(src), c["id"])
                       if os.path.exists(os.path.join(root, picture))
                       else "<div class='none'>plate file missing</div>")
            else:
                pic = "<div class='none'>%s</div>" % ("running" if c["state"] == "open"
                                                      else "no plate")
            note = (c.get("author") or c.get("critic") or {}).get("note") or c.get("failure", "")
            h.append("<div class='cand'>%s<p class='id'>%s %s</p><p><b>Defect:</b> %s</p>"
                     "<p><b>Change:</b> %s</p>%s<p class='sub'>%s%s</p></div>"
                     % (pic, c["id"], badge(c), e(c["defect"]), e(c["change"]),
                        "<p>%s</p>" % e(note) if note else "",
                        ("%.0f s" % c["seconds"]) if c.get("seconds") is not None else "",
                        (" &middot; {:,} tokens".format(c["tokens"])) if c.get("tokens") else ""))
        h.append("</div>")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(h))
    print("Wrote " + out_path)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("file")
    sub = p.add_subparsers(dest="cmd", required=True)
    x = sub.add_parser("release")
    x.add_argument("--candidates", type=int, required=True)
    x.add_argument("--seconds", type=int, required=True)
    x.add_argument("--words", required=True, help="the author's words, verbatim")
    x.add_argument("--window"); x.add_argument("--reference")
    x = sub.add_parser("clear"); x.add_argument("--words", required=True)
    x = sub.add_parser("open")
    x.add_argument("--lane", choices=LANES, required=True)
    x.add_argument("--defect", required=True); x.add_argument("--change", required=True)
    x.add_argument("--parent")
    x = sub.add_parser("progress", help="record measured completion and optional local ETA")
    x.add_argument("id")
    x.add_argument("percent", type=int, choices=range(100), metavar="0..99")
    x.add_argument("--eta", type=datetime.datetime.fromisoformat)
    x = sub.add_parser("fix"); x.add_argument("id"); x.add_argument("note")
    x = sub.add_parser("close"); x.add_argument("id")
    x.add_argument("--plate"); x.add_argument("--checks", choices=("pass", "fail"))
    x.add_argument("--diagnostic", help="read-only checkpoint image accompanying a failure")
    x.add_argument("--failed"); x.add_argument("--seconds", type=float, required=True)
    x.add_argument("--tokens", type=int)
    for who in ("critic", "verdict"):
        x = sub.add_parser(who); x.add_argument("id")
        x.add_argument("verdict", choices=VERDICTS); x.add_argument("note")
    x = sub.add_parser("card"); x.add_argument("id")
    sub.add_parser("status")
    x = sub.add_parser("board"); x.add_argument("--out", required=True)
    x.add_argument("--root", default=".")
    a = p.parse_args(argv)
    data = load(a.file)
    if a.cmd == "status":
        print(text_status(data)); return
    if a.cmd == "card":
        cmd_card(data, a); return
    if a.cmd == "board":
        html_board(data, a.out, a.root); return
    with writer(a.file):
        data = load(a.file)
        if a.cmd == "progress":
            c = find(data, a.id)
            if c["state"] != "open":
                sys.exit("Progress requires an open candidate.")
            c["progress"] = a.percent
            if a.eta is not None:
                c["eta"] = a.eta.isoformat(timespec="minutes")
            save(a.file, data)
            return
        {"release": cmd_release, "clear": cmd_clear, "open": cmd_open, "fix": cmd_fix,
     "close": cmd_close,
     "critic": lambda d, b: cmd_judge(d, b, "critic"),
     "verdict": lambda d, b: cmd_judge(d, b, "author")}[a.cmd](data, a)
        save(a.file, data)


if __name__ == "__main__":
    main()
