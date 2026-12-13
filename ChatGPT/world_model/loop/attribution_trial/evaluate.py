"""Consume frozen blind observations and apply the production grounding functions."""
import hashlib
import json
import re
import sys
from pathlib import Path
from datetime import datetime, timezone
from collect import ROOT, read, write

sys.path.insert(0, str(ROOT.parent))


def reviewer_json(raw):
    text = raw.strip()
    if text.startswith("```json") and text.endswith("```"):
        text = text[7:-3]
    return json.loads(text)


def prepare():
    from goal_card import decode_visual, make_card, render_card
    key = read(ROOT / "fixture-key.json")["pairs"]
    measured = read(ROOT / "verified-protections.json")
    reviews = read(ROOT / "reviewers.json")
    public = read(ROOT / "PUBLIC.json")
    cards = ROOT / "cards"
    cards.mkdir(exist_ok=True)
    for i, (tag, pair) in enumerate(key.items(), 1):
        raw = reviews.get(f"eye{i}")
        if not raw:
            continue
        picture = ROOT / "blind" / (tag + ".png")
        assert hashlib.sha256(picture.read_bytes()).hexdigest() == pair["sheet_sha256"]
        response = reviewer_json(raw["answer"])
        side = pair["candidate_side"]
        pref = response["preference"]
        order = ["candidate", "parent"] if side == "A" else ["parent", "candidate"]
        ranks = {"A": [["A"], ["B"]], "B": [["B"], ["A"]], "tie": [["A", "B"]], "unclear": None}
        # In these four frozen replies every standalone capital A/B names a panel.
        tagged = re.sub(r"\b(?:[Pp]anel )?([AB])\b", r"the [\1]", response["observation"])
        verdict, obs = decode_visual(order, ranks[pref], tagged)
        values = measured[tag]
        facts = dict(fixed_ok=pair["fixed_exact"], claims_supported=not values["failed_protections"],
            named_heads=pair["head_count"], parent_connected=values["connected"][0],
            candidate_connected=values["connected"][1], lost_heads=values["lost"],
            bench_parent_m=values["bench_m"][0], bench_candidate_m=values["bench_m"][1],
            bench_minimum_m=pair["bench_minimum_m"],
            target_measures={"flat_platform_percent":pair["flat_platform_percent"]})
        card = make_card("Reduce geometric step cuts on canyon walls while preserving fine relief and tributary branching.",
                         verdict, facts, visual_observation=obs)
        if (cards/(tag+'.json')).exists() and read(cards/(tag+'.json')) != card:
            raise ValueError('Decoded evidence differs from the issued goal card.')
        write(cards/(tag+".json"),card)
        (cards/(tag+".txt")).write_text(render_card(card), encoding="utf8")
        r = public["tickets"][f"C-{i:03}"]["agents"]
        stamp=datetime.now(timezone.utc).isoformat()
        r["verify"]=dict(status="complete",tokens=0,updated=stamp,note=f"Parent: {facts['parent_connected']} connected, {facts['bench_parent_m']} m bench. Candidate: {facts['candidate_connected']} connected, {facts['bench_candidate_m']} m bench. Protected minimum {facts['bench_minimum_m']} m. Lost named heads {facts['lost_heads']}. Traced {facts['named_heads']} heads.")
        r["visual"]=dict(status="complete",tokens=raw["tokens"],updated=raw["updated"],note=verdict+". "+obs)
        r["goal"]=dict(status="running",updated=stamp)
    public["summary"]=dict(status="Goal review in progress",note="Matched-age visual observations and verified branch and bench measurements are available.")
    write(ROOT/"PUBLIC.json",public)


def score():
    from goal_card import grounded_goal
    key = read(ROOT/"fixture-key.json")["pairs"]
    measured=read(ROOT/"verified-protections.json")
    reviews=read(ROOT/"reviewers.json")
    public=read(ROOT/"PUBLIC.json")
    results={}
    for i,(tag,pair) in enumerate(key.items(),1):
        raw=reviews[f"judge{i}"]
        card=read(ROOT/"cards"/(tag+".json"))
        ticket=public["tickets"][f"C-{i:03}"]
        try:
            reply=reviewer_json(raw["answer"])
            result=grounded_goal(card, reply)
            note=result["note"]
            disposition=result["disposition"]
        except (ValueError, KeyError,TypeError) as exc:
            result=None
            note="Rejected reviewer response. "+str(exc)
            disposition="invalid"
        veto=measured[tag]["failed_protections"]
        ticket["disposition"]=("Verification veto · "+", ".join(veto)+". " if veto else "")+disposition+". "+note
        ticket["agents"]["goal"]=dict(status="complete" if result else "invalid",updated=raw["updated"],tokens=raw["tokens"],note=raw["answer"])
        results[tag]=dict(expected=pair["expected"],raw=raw["answer"],validated=result,validation_note=note,
                          protections_failed=veto,matched=disposition==pair["expected"])
    count=sum(x["matched"] for x in results.values())
    public["summary"]=dict(status="Blind trial complete · go-live held",note=f"{count}/4 validated dispositions matched the frozen expectations. Expand each pair for raw reviewer output, measured evidence and the validated decision.")
    write(ROOT/"results.json",results)
    write(ROOT/"PUBLIC.json",public)

if __name__=="__main__":
    {"prepare":prepare,"score":score}[sys.argv[1]]()

