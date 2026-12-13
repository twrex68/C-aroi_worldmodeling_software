"""Candidate loop for LP terrain. One file, standard library only.

The unit of work is a CANDIDATE: one named defect, one change, one bounded run
on a fixed review window, one plate beside the reference. The author's verdict
on the plate is the only measure of progress.

    python loop.py FILE release --candidates 5 --seconds 4500 --words "..."
    python loop.py FILE open --lane canyon --defect "..." --change "..." [--parent C-003]
    python loop.py FILE open --lane canyon --revise C-004 --change "..."
    python loop.py FILE close C-004 --plate P.png --surface S.npy --claims CLAIMS.json
                                    --verify VERIFY.json --seconds 412 [--root REPO]
    python loop.py FILE close C-004 --failed "what actually happened" --seconds 30
    python loop.py FILE visual C-004 better "where and what" [--tokens N]
    python loop.py FILE tiebreak C-004 "the one extra test and its result"
    python loop.py FILE goal C-004 revise "what is wrong" --suggest "what to try" [--tokens N]
    python loop.py FILE protect "feature the author praised" --source C-005
    python loop.py FILE control C-004 visual private.json answers.json
    python loop.py FILE verdict C-004 accept "author's words"
    python loop.py FILE card C-005          (the one page a fresh chat reads)
    python loop.py FILE status
    python loop.py FILE board --out BOARD.html [--root REPO_ROOT]

FILE is CANDIDATES.json. It is created by the first release.
"""
import argparse
import datetime
import hashlib
import html
import json
import os
import sys
import time

if __package__:
    from .record_lock import writer
    from . import review_batch, milestones
else:
    from record_lock import writer
    import review_batch, milestones

LANES = ("canyon", "mountain", "plain", "join")
LANE_NAMES = {"canyon": "Canyon and mesa", "mountain": "Mountain and front range",
              "plain": "Hill and plain", "join": "Three families joined"}
VERDICTS = ("accept", "better", "same", "worse")
RUN_LIMIT = 900          # seconds for one candidate run, the standing default
FIX_LIMIT = 2
ROUND_LIMIT = 3          # builds on one defect: the first and two revisions
SILENT_LIMIT = 6         # closes in a row that put nothing before the author
VISUALS = ("better", "same", "worse", "cannot_tell")
DISPOSITIONS = ("pass", "revise", "reject", "unsure")


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def load(path):
    if not os.path.exists(path):
        return {"schema": "lp-candidate-loop-v1", "window": "", "reference": "",
                "releases": [], "candidates": []}
    for attempt in range(6):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except PermissionError:
            if os.name != "nt" or attempt == 5: raise
            time.sleep(.02 * (attempt+1))


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    for attempt in range(6):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if os.name != "nt" or attempt == 5: raise
            time.sleep(.02 * (attempt+1))


def find(data, cid):
    for c in data["candidates"]:
        if c["id"] == cid:
            return c
    sys.exit("No candidate " + cid)


def judged(c):
    """Honor author feedback; include completed visual findings on automatic runs."""
    verdict = (c.get("author") or {}).get("verdict") or (c.get("critic") or {}).get("verdict")
    if verdict or not c.get("automatic_progress") or not disposition(c):
        return verdict
    return (c.get("visual") or {}).get("verdict")


def reviewed(c):
    """True for a candidate made under the review loop (it has a thread)."""
    return bool(c.get("thread"))


def disposition(c):
    return (c.get("goal") or {}).get("disposition")


def review_tokens(c):
    return sum((c.get(k) or {}).get("tokens") or 0 for k in ("verify", "visual", "tiebreak", "goal"))


def thread_of(data, c):
    return [x for x in data["candidates"] if x.get("thread") == c.get("thread")]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def cleared(data, cid):
    return any(k.get("after") == cid for k in data.get("cleared", []))


def answered(data, c):
    """The author has judged this candidate or the one surfaced as its thread's best."""
    if c.get("author"):
        return True
    best = (c.get("goal") or {}).get("best")
    return bool(best and find(data, best).get("author"))


def anchor(data, key):
    """Working baseline or last author-approved plate; older records fall back to
    the last plate the author approved as progress."""
    if key in data:
        return data[key]
    ok = [c["id"] for c in data["candidates"]
          if (c.get("author") or {}).get("verdict") == "accept"]
    return ok[-1] if ok else ""


def attention(data):
    """What is actually waiting for the author. Nothing else asks for them."""
    out = [(hold["ticket"], hold["reason"]) for hold in data.get("audit_holds", []) if not hold.get("resolution")]
    for c in data["candidates"]:
        if not reviewed(c) or answered(data, c):
            continue
        d = disposition(c)
        if d == "pass" and not c.get("automatic_progress"):
            out.append((c["id"], "PASS: reviewers found measured and visible improvement."))
        elif d == "unsure":
            out.append((c["id"], "UNSURE: reviewers could not decide. " + c["goal"]["note"]))
        elif d in ("revise", "reject") and c.get("round", 1) >= ROUND_LIMIT:
            best = c["goal"].get("best") or c["id"]
            out.append((best, "Three builds on this defect without a pass. Best of the "
                        "three is shown with the reviewers' reasons."))
    return out


def release_state(data):
    if not data["releases"]:
        return None
    r = data["releases"][-1]
    mine = data["candidates"][r["from_index"]:]
    return {"release": r, "opened": len(mine),
            "review_tokens": sum(review_tokens(c) for c in mine),
            "seconds": sum(c.get("seconds") or 0 for c in mine)}


def stops(data):
    out = [hold["reason"] for hold in data.get("audit_holds", []) if not hold.get("resolution")]
    if data.get("review_installation_pending"):
        out.append("Awaiting the approved reference set, shadow replay and separate go-live decision.")
    rs = release_state(data)
    if rs is None:
        out.append("No author release is recorded.")
    else:
        r = rs["release"]
        if rs["opened"] >= r["candidates"]:
            out.append("The released batch of %d candidates is used." % r["candidates"])
        if rs["seconds"] >= r["seconds"]:
            out.append("The released %d owner seconds are used." % r["seconds"])
        each = r.get("review_tokens_each")
        if each:
            for c in data["candidates"][r["from_index"]:]:
                if review_tokens(c)>=each and not cleared(data,c["id"]):out.append(c["id"]+" reached its review token cap.")
        cap = r.get("review_tokens")
        if cap and rs["review_tokens"] >= cap:
            out.append("The released %s review tokens are used." % "{:,}".format(cap))
    closed = [c for c in data["candidates"] if c["state"] != "open"]
    ctl = data.get("controls", [])
    if ctl and ctl[-1]["result"] == "fail":
        out.append("The visual reviewer failed its control pair. Automatic review is "
                   "suspended; every plate goes to the author until a control passes.")
    if (len(closed) >= 2 and all(c.get("false_report") for c in closed[-2:])
            and not cleared(data, closed[-1]["id"])):
        out.append("Two false reports in a row: the builder's claims did not match "
                   "the saved surface.")
    for c in closed:
        if (reviewed(c) and disposition(c) in ("revise", "reject")
                and c.get("round", 1) >= ROUND_LIMIT and not answered(data, c)
                and not cleared(data, c["id"])
                and c is thread_of(data, c)[-1]):
            out.append("%s: %d builds on one defect without a pass. Surfaced to the "
                       "author." % (c["id"], ROUND_LIMIT))
    silent = 0
    for c in reversed(closed):
        if not reviewed(c) or answered(data, c) or disposition(c) in ("pass", "unsure") \
                or cleared(data, c["id"]):
            break
        silent += 1
    if silent >= SILENT_LIMIT:
        out.append("%d closes in a row with nothing shown to the author." % silent)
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


def agreement(cs):
    """How often the reviewers' call matched the author's later verdict."""
    both = [c for c in cs if c.get("author") and disposition(c) in ("pass", "revise", "reject")]
    if not both:
        return "no cases yet"
    good = sum(1 for c in both
               if (disposition(c) == "pass") == (c["author"]["verdict"] in ("accept", "better")))
    return "%d of %d agree" % (good, len(both))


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
        "awaiting_author": ([c["id"] for c in plates if not c.get("author")
                             and not reviewed(c)]
                            + [cid for cid, _ in attention(data)]),
        "revised": sum(1 for c in cs if disposition(c) == "revise"),
        "rejected": sum(1 for c in cs if disposition(c) == "reject"),
        "false_reports": len({c["id"] for c in cs if c.get("false_report")} |
                             {cid for h in data.get("audit_holds", []) for cid in h["affected"]}),
        "review_tokens": sum(review_tokens(c) for c in cs),
        "agreement": agreement(cs),
        "seconds": sum(c.get("seconds") or 0 for c in closed),
        "tokens_per_plate": (sum(tokens) // len(tokens)) if tokens else None,
        "first_try": len(first_try),
        "stops": stops(data), "release": release_state(data),
    }


# ---------------------------------------------------------------- commands

def cmd_release(data, a):
    if data.get("review_installation_pending") and not (a.approved_reference and a.go_live_words):
        sys.exit("Reference approval and the separate author go-live decision are pending.")
    if data.get("review_installation_pending"):
        if not (a.review_tokens and a.review_tokens_each): sys.exit("Set the measured review caps.")
        data["review_installation_pending"]=False
        data["review_authority"]={"approved_reference":a.approved_reference,"go_live_words":a.go_live_words}

    data["releases"].append({"date": now(), "candidates": a.candidates,
                             "seconds": a.seconds, "words": a.words,
                             "review_tokens": a.review_tokens,
                             "review_tokens_each": a.review_tokens_each,
                             "from_index": len(data["candidates"]),
                             "automatic_progress": getattr(a, "automatic_progress", False)})
    if a.window:
        data["window"] = a.window
    if a.reference:
        data["reference"] = a.reference
    print("Release recorded: %d candidates, %d owner seconds." % (a.candidates, a.seconds))


def cmd_audit_stop(data, a):
    ticket = find(data, a.id)
    for cid in a.affected:
        find(data, cid)
    digest = sha256(a.evidence)
    holds = data.setdefault("audit_holds", [])
    if any(h["sha256"] == digest for h in holds):
        sys.exit("Audit already recorded.")
    holds.append(dict(ticket=ticket["id"], affected=a.affected, evidence=a.evidence,
                      sha256=digest, reason=a.reason, date=now()))
    print("STOP. " + a.reason)


def cmd_clear(data, a):
    closed = [c for c in data["candidates"] if c["state"] != "open"]
    if not closed:
        sys.exit("Nothing to clear.")
    for hold in data.get("audit_holds", []):
        if not hold.get("resolution"):
            hold["resolution"] = {"words": a.words, "date": now()}
    data.setdefault("cleared", []).append(
        {"date": now(), "after": closed[-1]["id"], "words": a.words})
    print("Stop cleared after %s on the author's words." % closed[-1]["id"])


def cmd_open(data, a):
    if attention(data):
        sys.exit("A surfaced decision is waiting for the author.")
    halt = stops(data)
    if halt:
        sys.exit("STOP. " + " ".join(halt))
    if any(c["state"] == "open" and c["lane"] == a.lane for c in data["candidates"]):
        sys.exit("Lane %s already has an open candidate. Close it first." % a.lane)
    for c in data["candidates"]:
        if c["lane"] == a.lane and reviewed(c) and c["state"] == "plate" \
                and not disposition(c):
            sys.exit("%s has a plate with no review disposition. Finish its review "
                     "before opening another candidate in this lane." % c["id"])
    if a.revise:
        prev = find(data, a.revise)
        if prev["lane"] != a.lane:
            sys.exit("A revision stays in its lane.")
        if disposition(prev) != "revise":
            sys.exit("--revise needs a candidate whose disposition is revise.")
        if prev is not thread_of(data, prev)[-1]:
            sys.exit(a.revise + " has already been revised.")
        if prev.get("round", 1) >= ROUND_LIMIT:
            sys.exit("STOP. %d builds on this defect. Surface it to the author."
                     % ROUND_LIMIT)
        thread, rnd, defect = prev["thread"], prev["round"] + 1, prev["defect"]
        parent = a.parent or prev.get("parent") or anchor(data, "baseline")
    else:
        if not a.defect:
            sys.exit("A new candidate needs --defect.")
        thread = "T-%03d" % (len({c["thread"] for c in data["candidates"]
                                  if c.get("thread")}) + 1)
        rnd, defect = 1, a.defect
        parent = a.parent or anchor(data, "baseline")
    if parent:
        find(data, parent)
    cid = "C-%03d" % (len(data["candidates"]) + 1)
    data["candidates"].append({
        "id": cid, "lane": a.lane, "state": "open", "opened": now(),
        "parent": parent, "defect": defect, "change": a.change,
        "thread": thread, "round": rnd, "fixes": 0,
        "automatic_progress": release_state(data)["release"].get("automatic_progress", False),
        "goal_format": "grounded-v1" if a.lane == "canyon" else "legacy"})
    requirements = data.get("required_verify_checks", {}).get(a.lane, [])
    if requirements:
        data["candidates"][-1]["required_verify_checks"] = list(requirements)
    print(cid)


def validate_required_checks(candidate, report):
    """A recovered lane must keep its saved-surface checks on future plate closes."""
    checks = report.get("checks", {})
    for key in candidate.get("required_verify_checks", []):
        if not isinstance(checks, dict) or type(checks.get(key)) is not bool:
            sys.exit("Missing required verification result: " + key)
        if report["passed"] and not checks[key]:
            sys.exit("Verification pass contradicts required check: " + key)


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
        if not (a.plate and a.surface and a.claims and a.verify):
            sys.exit("A plate close needs --plate, --surface, --claims and --verify. "
                     "The builder's word that checks passed is not accepted.")
        norm = lambda q: q.replace(chr(92), "/")
        full = lambda q: os.path.join(a.root, q)
        for q in (a.plate, a.surface, a.claims, a.verify):
            if not os.path.exists(full(q)):
                sys.exit("Missing file: " + q)
        with open(full(a.verify), encoding="utf-8") as f:
            v = json.load(f)
        for key in ("candidate", "surface_sha256", "passed", "claims_supported", "summary"):
            if key not in v:
                sys.exit("VERIFY report lacks '%s'." % key)
        with open(full(a.claims), encoding="utf-8") as f:
            claims = json.load(f)
        if v.get("claims_sha256") != sha256(full(a.claims)):
            sys.exit("Verify does not bind the submitted claim sheet.")
        if claims.get("candidate") != c["id"] or any(type(v[k]) is not bool for k in ("passed", "claims_supported")):
            sys.exit("Invalid candidate claims or verify flags.")
        validate_required_checks(c, v)
        if v["candidate"] != c["id"]:
            sys.exit("VERIFY report is for %s." % v["candidate"])
        if v["surface_sha256"] != sha256(full(a.surface)):
            sys.exit("VERIFY report does not describe this surface file (hash differs).")
        if type(v.get("tokens",0)) is not int or v.get("tokens",0)<0:
            sys.exit("Invalid verify token count.")
        c["plate"], c["surface"] = norm(a.plate), norm(a.surface)
        c["claims"] = norm(a.claims)
        c["verify"] = {"report": norm(a.verify), "report_sha256": sha256(full(a.verify)), "passed": bool(v["passed"]),
                       "claims_supported": bool(v["claims_supported"]),
                       "summary": v["summary"], "tokens": v.get("tokens")}
        if not v["claims_supported"]:
            c["false_report"] = True
        if not v["passed"]:
            c["state"] = "failed"
            c["failure"] = "Fixed checks failed on the saved surface: " + v["summary"]
        elif not v["claims_supported"]:
            c["state"] = "failed"
            c["false_report"] = True
            c["failure"] = "FALSE REPORT. " + v["summary"]
        else:
            c["state"] = "plate"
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
    if who == "critic" and not reviewed(c):
        require_batch(data, c, "visual", a.verdict)
    if who == "critic" and reviewed(c):
        sys.exit("Use visual on reviewed candidates.")
    if who == "author":
        data.setdefault("baseline", anchor(data, "baseline"))
    c[who] = {"verdict": a.verdict, "note": a.note, "date": now()}
    if who == "author" and a.verdict == "accept":
        data["anchor"] = c["id"]
    print("%s %s: %s" % (a.id, who, a.verdict))
    for s in stops(data):
        print("STOP. " + s)


def _review_cap(data, c):
    rs = release_state(data)
    each = rs and rs["release"].get("review_tokens_each")
    if each and review_tokens(c) >= each:
        print("STOP. %s has used %s review tokens against %s for one candidate. "
              "No further review calls on it." % (c["id"], "{:,}".format(review_tokens(c)),
                                                  "{:,}".format(each)))


def cmd_visual(data, a):
    c = find(data, a.id)
    if c["state"] != "plate" or not reviewed(c):
        sys.exit(a.id + " has no verified plate to review.")
    review_allowed(data,c)
    if c.get("visual"):
        sys.exit("The visual reviewer speaks once per candidate. Use tiebreak for "
                 "the one extra test.")
    keyed = getattr(a, "blind_key", None)
    if c.get("goal_format") == "grounded-v1" or keyed:
        if a.verdict or a.note or not all((keyed, a.sheet, a.ranking)):
            sys.exit("Visual review requires --blind-key KEY --sheet PNG --ranking REVIEW_JSON.")
        if __package__:
            from .goal_card import decode_visual
        else:
            from goal_card import decode_visual
        try:
            with open(keyed,encoding="utf-8-sig") as fh:
                key = json.load(fh)
            if key["sheet_sha256"] != sha256(a.sheet):
                raise ValueError("Blind key does not match the reviewed sheet.")
            with open(a.ranking,encoding="utf-8-sig") as fh:
                review = json.load(fh)
            a.verdict,a.note = decode_visual(key["order"],review["ranking"],review["observation"])
            c["visual_binding"] = {"key_sha256":sha256(keyed),"sheet_sha256":key["sheet_sha256"],
                                   "ranking_sha256":sha256(a.ranking)}
        except (OSError, ValueError, KeyError, TypeError) as exc:
            sys.exit("Visual evidence check failed: " + str(exc))
    elif not a.verdict or not a.note:
        sys.exit("Legacy visual review needs a verdict and observation.")
    require_batch(data, c, "visual", a.verdict)
    c["visual"] = {"verdict": a.verdict, "note": a.note, "date": now(), "tokens": a.tokens}
    if a.verdict != "cannot_tell":
        c["critic"] = {"verdict": a.verdict, "note": a.note, "date": now()}
    print("%s visual: %s" % (a.id, a.verdict))
    _review_cap(data, c)


def review_allowed(data,c):
    if any(not h.get("resolution") for h in data.get("audit_holds", [])):
        sys.exit("STOP. An independent audit requires an author decision.")
    rs=release_state(data)
    if not rs: sys.exit("No review release.")
    r=rs["release"]
    if ((r.get("review_tokens_each") and review_tokens(c)>=r["review_tokens_each"]) or
            (r.get("review_tokens") and rs["review_tokens"]>=r["review_tokens"])):
        sys.exit("STOP. Review token cap reached.")
    if data.get("controls") and data["controls"][-1]["result"]=="fail":
        sys.exit("STOP. Reviewer control failed.")


def cmd_tiebreak(data, a):
    c = find(data, a.id)
    review_allowed(data,c)
    if not c.get("visual"):
        sys.exit("Tiebreak follows the visual review.")
    if c.get("goal"):
        sys.exit("The disposition is already recorded.")
    if c.get("tiebreak"):
        sys.exit("One tiebreak per candidate. Record unsure and surface it.")
    c["tiebreak"] = {"note": a.note, "tokens": a.tokens, "date": now()}
    print("%s tiebreak recorded." % a.id)


def cmd_goal(data, a):
    c = find(data, a.id)
    review_allowed(data,c)
    if not c.get("visual"):
        sys.exit("The goal review follows the visual review.")
    if c.get("goal"):
        sys.exit(a.id + " already has a disposition. Only the author changes it.")
    if c.get("goal_format") == "grounded-v1" or getattr(a, "reply", None):
        if not getattr(a, "reply", None) or any((a.disposition, a.note, a.suggest)):
            sys.exit("This goal requires --reply JSON_FILE and --root REPO. Use goal-card first.")
        if __package__:
            from .goal_card import candidate_card, grounded_goal
        else:
            from goal_card import candidate_card, grounded_goal
        try:
            with open(a.reply, encoding="utf-8-sig") as fh:
                reply = json.load(fh)
            result = grounded_goal(candidate_card(c, a.root), reply)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            sys.exit("Goal evidence check failed: " + str(exc))
        a.disposition, a.note, a.suggest = result["disposition"], result["note"], result["suggest"]
    elif not a.disposition or not a.note:
        sys.exit("Legacy goal needs a disposition and note.")
    require_batch(data, c, "goal", None)
    vis = c["visual"]["verdict"]
    if a.disposition == "pass" and vis != "better":
        sys.exit("PASS needs a visual verdict of better. This one is %s." % vis)
    if vis == "cannot_tell" and a.disposition != "unsure":
        sys.exit("The visual reviewer could not tell. The disposition is unsure.")
    if a.disposition == "revise" and not a.suggest:
        sys.exit("REVISE needs --suggest: what the builder should try.")
    ctl = data.get("controls", [])
    if ctl and ctl[-1]["result"] == "fail" and a.disposition != "unsure":
        sys.exit("Automatic review is suspended. Record unsure; the author judges.")
    if c.get("round") == ROUND_LIMIT and a.disposition in ("revise", "reject") and a.best not in [x["id"] for x in thread_of(data,c) if x["state"] == "plate"]:
        sys.exit("Name the best plate in this thread.")
    c["goal"] = {"disposition": a.disposition, "note": a.note, "date": now(),
                 "suggest": a.suggest or "", "best": a.best or "", "tokens": a.tokens}
    if a.disposition == "pass":
        data["baseline"] = c["id"]
    print("%s disposition: %s" % (a.id, a.disposition))
    _review_cap(data, c)
    for cid, why in attention(data):
        if cid == c["id"] or cid == a.best:
            print("SURFACE TO THE AUTHOR. %s: %s" % (cid, why))
    for s in stops(data):
        print("STOP. " + s)


def cmd_protect(data, a):
    if a.source:
        find(data, a.source)
    data.setdefault("protected", []).append(
        {"feature": a.feature, "source": a.source or "", "date": now()})
    print("Protected: " + a.feature)


def require_batch(data, c, role, verdict):
    records = [r for r in data.get("controls", []) if r.get("candidate") == c["id"]
               and r.get("role") == role]
    if not records or records[-1]["result"] != "pass":
        sys.exit("A passing two-order batch is required for this reviewer.")
    if records[-1]["verdict"] == "no verdict" or (verdict is not None and records[-1]["verdict"] != verdict):
        sys.exit("No verdict. The two orders and review must agree.")


def cmd_control(data, a):
    c = find(data, a.id)
    if c["state"] != "plate" or c.get(a.role) or (a.role == "goal" and not reviewed(c)):
        sys.exit("Controls require a verified plate awaiting this review.")
    with open(a.key, encoding="utf-8-sig") as f:
        key = json.load(f)
    with open(a.answers, encoding="utf-8-sig") as f:
        answers = json.load(f)
    controls = data.setdefault("controls", [])
    if any(r.get("candidate") == a.id and r.get("role") == a.role and
           r["result"] == "pass" for r in controls):
        sys.exit("Reviewer already judged this comparison.")
    if any(r.get("batch") == key["batch"] for r in controls):
        sys.exit("Batch already judged.")
    result, verdict = review_batch.evaluate(key, answers, a.id, a.role)
    controls.append(dict(result=result, verdict=verdict, date=now(), candidate=a.id,
                         role=a.role, batch=key["batch"], key_sha256=sha256(a.key),
                         answers_sha256=sha256(a.answers)))
    print("Reviewer control", result, verdict)


def cmd_milestone(data, a):
    row = data.setdefault("milestones", {}).setdefault(str(a.number), {})
    if row.get("author_words"):
        sys.exit("Already closed by the author")
    row.update(status=a.status, evidence=a.evidence, date=now())


def cmd_card(data, a):
    c = find(data, a.id)
    lane = [x for x in data["candidates"] if x["lane"] == c["lane"] and x["id"] != c["id"]
            and x["state"] != "open"][-3:]
    print("CANDIDATE %s   lane: %s" % (c["id"], LANE_NAMES[c["lane"]]))
    print("Window: " + (data.get("window") or "not set"))
    print("Reference: " + (data.get("reference") or "not set"))
    print("Start from: " + (c["parent"] or "the lane's registered starting surface"))
    print("Working baseline: %s   Last author-approved: %s. Compare with both."
          % (anchor(data, "baseline") or "none", anchor(data, "anchor") or "none"))
    if reviewed(c):
        print("Round %d of %d on this defect." % (c.get("round", 1), ROUND_LIMIT))
    if data.get("protected"):
        print("Must not be damaged (the author praised these):")
        for f in data["protected"]:
            print("  - %s%s" % (f["feature"], " (%s)" % f["source"] if f["source"] else ""))
    for x in thread_of(data, c) if reviewed(c) else []:
        if x is not c and x.get("goal"):
            print("Reviewers on %s: %s. %s Try: %s" % (
                x["id"], x["goal"]["disposition"], x["goal"]["note"],
                x["goal"]["suggest"] or "nothing suggested"))
    print("Defect to remove: " + c["defect"])
    print("The one change: " + c["change"])
    print("Bound: one run of at most %d s, %d fixes, then close." % (RUN_LIMIT, FIX_LIMIT))
    print("Done means: saved surface, plate at the reference's scale and lighting,")
    print("  CLAIMS.json, and an independent VERIFY.json bound to the surface hash.")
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
             "Baseline           working %s, last author-approved %s"
             % (anchor(data, "baseline") or "none", anchor(data, "anchor") or "none"),
             "Review loop        %d sent back, %d rejected, %d false reports, "
             "%s review tokens" % (s["revised"], s["rejected"], s["false_reports"],
                                   "{:,}".format(s["review_tokens"])),
             "Reviewers vs you   %s" % s["agreement"],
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
    d = disposition(c)
    if not a and reviewed(c):
        if d == "pass":
            return ("<span class='v better'>&#10003; reviewers: progress</span>" if c.get("automatic_progress")
                    else "<span class='v better'>&#10003; reviewers: pass, awaiting you</span>")
        if d == "unsure":
            return "<span class='v wait'>? reviewers unsure, awaiting you</span>"
        if d in ("revise", "reject"):
            return "<span class='v same'>&#8617; %s, round %d</span>" % (
                "sent back" if d == "revise" else "rejected", c.get("round", 1))
        return "<span class='v open'>&#9654; in review</span>"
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
    h.append(milestones.render(data))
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
    x.add_argument("--automatic-progress", action="store_true", help="Advance reviewer passes without requesting an author verdict")
    x.add_argument("--window"); x.add_argument("--reference")
    x.add_argument("--approved-reference", help="author-approved reference set")
    x.add_argument("--go-live-words", help="separate author decision, verbatim")
    x.add_argument("--review-tokens", type=int, help="cap on review tokens for the release")
    x.add_argument("--review-tokens-each", type=int, help="cap per candidate")
    x = sub.add_parser("audit-stop", help="Record contradicted builder reports and halt new work")
    x.add_argument("id"); x.add_argument("--affected", nargs="+", required=True)
    x.add_argument("--evidence", required=True); x.add_argument("--reason", required=True)
    x = sub.add_parser("clear"); x.add_argument("--words", required=True)
    x = sub.add_parser("open")
    x.add_argument("--lane", choices=LANES, required=True)
    x.add_argument("--defect"); x.add_argument("--change", required=True)
    x.add_argument("--parent"); x.add_argument("--revise", metavar="C-00N")
    x = sub.add_parser("progress", help="record measured completion and optional local ETA")
    x.add_argument("id")
    x.add_argument("percent", type=int, choices=range(100), metavar="0..99")
    x.add_argument("--eta", type=datetime.datetime.fromisoformat)
    x = sub.add_parser("fix"); x.add_argument("id"); x.add_argument("note")
    x = sub.add_parser("close"); x.add_argument("id")
    x.add_argument("--plate"); x.add_argument("--surface"); x.add_argument("--claims")
    x.add_argument("--verify"); x.add_argument("--root", default=".")
    x.add_argument("--diagnostic", help="read-only checkpoint image accompanying a failure")
    x.add_argument("--failed"); x.add_argument("--seconds", type=float, required=True)
    x.add_argument("--tokens", type=int)
    for who in ("critic", "verdict"):
        x = sub.add_parser(who); x.add_argument("id")
        x.add_argument("verdict", choices=VERDICTS); x.add_argument("note")
    x = sub.add_parser("visual"); x.add_argument("id")
    x.add_argument("verdict", choices=VISUALS,nargs="?"); x.add_argument("note",nargs="?")
    x.add_argument("--blind-key"); x.add_argument("--sheet"); x.add_argument("--ranking")
    x.add_argument("--tokens", type=int)
    x = sub.add_parser("tiebreak"); x.add_argument("id"); x.add_argument("note")
    x.add_argument("--tokens", type=int)
    x = sub.add_parser("goal"); x.add_argument("id")
    x.add_argument("disposition", choices=DISPOSITIONS, nargs="?"); x.add_argument("note", nargs="?")
    x.add_argument("--reply", help="structured goal response JSON"); x.add_argument("--root", default=".")
    x.add_argument("--suggest"); x.add_argument("--best", metavar="C-00N")
    x.add_argument("--tokens", type=int)
    x = sub.add_parser("protect"); x.add_argument("feature"); x.add_argument("--source")
    x = sub.add_parser("milestone")
    x.add_argument("number", type=int, choices=range(1, 9))
    x.add_argument("status", choices=("checks passed", "failed"))
    x.add_argument("evidence")
    x = sub.add_parser("control")
    x.add_argument("id")
    x.add_argument("role", choices=("visual", "goal"))
    x.add_argument("key")
    x.add_argument("answers")
    x = sub.add_parser("card"); x.add_argument("id")
    x = sub.add_parser("goal-card", help="emit the common progress rubric and bounded reviewer evidence")
    x.add_argument("id"); x.add_argument("--root", default=".")
    sub.add_parser("status")
    x = sub.add_parser("board"); x.add_argument("--out", required=True)
    x.add_argument("--root", default=".")
    a = p.parse_args(argv)
    if a.cmd in ("status","card","board","goal-card"):
        data = load(a.file)
    for key in ("tokens","seconds","review_tokens","review_tokens_each"):
        val=getattr(a,key,None)
        if val is not None and (val < 0 or not __import__("math").isfinite(val)):
            sys.exit("Invalid cost.")
    if a.cmd=="release" and any(v is not None and v<=0 for v in (a.candidates,a.seconds,a.review_tokens,a.review_tokens_each)):
        sys.exit("Release amounts must be positive.")
    if a.cmd == "goal-card":
        if __package__:
            from .goal_card import candidate_prompt
        else:
            from goal_card import candidate_prompt
        print(candidate_prompt(find(data, a.id), a.root)); return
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
        {"release": cmd_release, "audit-stop": cmd_audit_stop, "clear": cmd_clear, "open": cmd_open, "fix": cmd_fix,
     "close": cmd_close, "visual": cmd_visual, "tiebreak": cmd_tiebreak,
     "goal": cmd_goal, "protect": cmd_protect, "control": cmd_control, "milestone": cmd_milestone,
     "critic": lambda d, b: cmd_judge(d, b, "critic"),
     "verdict": lambda d, b: cmd_judge(d, b, "author")}[a.cmd](data, a)
        save(a.file, data)


if __name__ == "__main__":
    main()
