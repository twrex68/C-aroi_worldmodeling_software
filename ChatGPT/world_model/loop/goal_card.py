"""Bind the goal review to the recorded visual direction and verified measurements."""
import hashlib
import json
import math
import re
from pathlib import Path

RUBRIC = Path(__file__).with_name("GOAL-RUBRIC.md")
VISUALS = {"better", "same", "worse", "cannot_tell"}
DISPOSITIONS = {"pass", "revise", "reject", "unsure"}


def prompt(target, visual, evidence):
    """Original format retained for reproducing archived trial packets."""
    card = {"target": target, "visual": visual, "verification": evidence}
    return RUBRIC.read_text(encoding="utf-8-sig").strip() + "\n\n" + json.dumps(card, ensure_ascii=False, indent=2, allow_nan=False)


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def decode_visual(order, ranking, observation=""):
    """Resolve explicit panel references from the shuffled key, independently of the prose."""
    if not isinstance(order, list) or sorted(order) not in (["candidate","parent"], ["anchor","candidate","parent"]):
        raise ValueError("The sheet needs exactly one candidate and one parent, plus an optional anchor.")
    labels = dict(zip("ABC", order))
    if ranking is None:
        verdict = "cannot_tell"
    else:
        if not isinstance(ranking, list) or any(not isinstance(tier,list) or not tier for tier in ranking):
            raise ValueError("Expected nonempty ranked tiers of panel labels.")
        flat = [letter for tier in ranking for letter in tier]
        if any(type(label) is not str for label in flat) or sorted(flat) != sorted(labels):
            raise ValueError("Rank each displayed panel exactly once.")
        ranks = {labels[letter]: rank for rank,tier in enumerate(ranking) for letter in tier}
        delta = ranks["candidate"] - ranks["parent"]
        verdict = "same" if delta == 0 else "better" if delta < 0 else "worse"
    def normalize(raw):
        if type(raw) is not str:raise ValueError("Visual observation must be text.")
        def substitute(match):
            letter = match.group(1) or match.group(2)
            if letter not in labels:raise ValueError("Observation references an absent panel.")
            return labels[letter]
        clean = re.sub(r"\[([ABC])\]|\b[Pp]anel ([ABC])\b", substitute, raw)
        if re.search(r"\b[ABC]\b",clean):
            raise ValueError("Use [A], [B] or [C] for panel references to keep attribution explicit.")
        return clean
    if isinstance(observation,dict):
        if set(observation) - set(labels):raise ValueError("Observation references an absent panel.")
        text = " ".join(labels[k].capitalize() + ": " + normalize(value) for k,value in observation.items())
    else:
        text = normalize(observation)
    return verdict,text



def make_card(target, visual_verdict, evidence, visual_observation=""):
    if visual_verdict not in VISUALS:
        raise ValueError("Unknown candidate-versus-parent visual direction.")
    old, new, total = (evidence.get(k) for k in ("parent_connected", "candidate_connected", "named_heads"))
    lost = evidence.get("lost_heads")
    branch_status = "unknown"
    if isinstance(lost, list) and lost:
        branch_status = "lost"
    elif (lost == [] and all(type(n) is int for n in (old, new, total))
          and total > 0 and 0 <= old <= new <= total):
        branch_status = "held"
    widths = {side: evidence.get("bench_" + side + "_m") for side in ("parent", "candidate")}
    minimum = evidence.get("bench_minimum_m")
    bench_status = "unknown"
    if all(finite(v) and v >= 0 for v in (*widths.values(), minimum)):
        bench_status = "held" if widths["candidate"] >= minimum else "lost"
    card = {
        "target": target,
        "visual": {"candidate_compared_with_parent": visual_verdict, "observation": visual_observation},
        "verification": {
            "fixed_ok": evidence.get("fixed_ok"), "claims_supported": evidence.get("claims_supported"),
            "named_branches": {"status": branch_status, "traced": total,
                               "connected": {"parent": old, "candidate": new}, "lost_ids": lost},
            "protected_bench": {"status": bench_status, "continuous_width_m": widths, "minimum_m": minimum},
            "target_measures": evidence.get("target_measures", {}),
        }
    }
    for name, values in card["verification"]["target_measures"].items():
        if not isinstance(values, dict) or set(values) != {"parent", "candidate"}:
            raise ValueError(f"Measure {name} requires explicit parent and candidate keys.")
    return card


def render_card(card):
    output = ("Return one JSON object with exactly disposition, visual_verdict, branch_status, "
              "bench_status, bench_parent_m and bench_candidate_m. Apply the rubric for disposition. "
              "Copy visual_verdict from candidate_compared_with_parent. Copy both verified statuses "
              "(held, lost or unknown) and the two labeled widths (metres or null). "
              "The controller renders the note from the evidence.")
    return RUBRIC.read_text(encoding="utf-8-sig").strip() + "\n\n" + output + "\n\n" + json.dumps(card, ensure_ascii=False, indent=2, allow_nan=False)


def grounded_goal(card, reply):
    """Validate a single model result before it can enter an authoritative goal record."""
    verification = card["verification"]
    branches = verification["named_branches"]
    bench = verification["protected_bench"]
    widths = bench["continuous_width_m"]
    visual = card["visual"]["candidate_compared_with_parent"]
    expected = {"visual_verdict": visual, "branch_status": branches["status"],
                "bench_status": bench["status"], "bench_parent_m": widths["parent"],
                "bench_candidate_m": widths["candidate"]}
    if not isinstance(reply, dict) or set(reply) != {"disposition", *expected}:
        raise ValueError("Goal reply must use the six specified fields.")
    for key, value in expected.items():
        if reply[key] != value or type(reply[key]) is bool:
            raise ValueError(f"Goal reply contradicts verified {key}.")
    disposition = reply["disposition"]
    if disposition not in DISPOSITIONS:
        raise ValueError("Unknown disposition.")
    status = (branches["status"], bench["status"])
    if "lost" in status and disposition != "revise":
        raise ValueError("Verified protection loss requires revise.")
    if "unknown" in status and "lost" not in status and disposition != "unsure":
        raise ValueError("Unmeasured protection requires unsure.")
    confirmed_tie = (visual == "same" and status == ("held", "held")
                     and verification["fixed_ok"] is True and verification["claims_supported"] is True)
    if confirmed_tie:
        disposition = "revise"
    if disposition == "pass" and (visual != "better" or verification["fixed_ok"] is not True
                                  or verification["claims_supported"] is not True):
        raise ValueError("Progress needs a visible gain and supported checks.")
    note = [f"Candidate compared with parent: {visual}."]
    if confirmed_tie and reply["disposition"] != disposition:
        note.append(f"Reviewer proposed {reply['disposition']}. The confirmed visual tie requires revision under the author’s rubric.")
    note.append(f"Named branches: {branches['status']}. Connected heads: parent {branches['connected']['parent']}, candidate {branches['connected']['candidate']}, traced {branches['traced']}.")
    if branches["lost_ids"]:
        note.append("Lost head IDs: " + ", ".join(map(str,branches["lost_ids"])) + ".")
    note.append(f"Protected bench: {bench['status']}. Continuous width: parent {widths['parent']} m, candidate {widths['candidate']} m, required minimum {bench['minimum_m']} m.")
    if "lost" in status:
        suggestion = "Restore the failed protected features before reviewing this change again."
    elif disposition == "revise":
        suggestion = "Revise the requested terrain feature and compare it at the same scale."
    else:
        suggestion = ""
    return {"disposition": disposition, "note": " ".join(note), "suggest": suggestion}


def candidate_card(candidate, root):
    if not candidate.get("visual") or not candidate.get("verify"):
        raise ValueError("Goal review needs visual and verification evidence.")
    root = Path(root)
    raw_report = (root / candidate["verify"]["report"]).read_bytes()
    bound = candidate["verify"].get("report_sha256")
    if bound and hashlib.sha256(raw_report).hexdigest() != bound:
        raise ValueError("The saved verification report changed after plate close.")
    report = json.loads(raw_report)
    raw = (root / candidate["claims"]).read_bytes()
    if report["candidate"] != candidate["id"] or hashlib.sha256(raw).hexdigest() != report["claims_sha256"]:
        raise ValueError("The verification report is not bound to these claims.")
    claims = json.loads(raw)
    measures = report.get("measures", {})
    def pair(key):
        return {side: measures.get(side, {}).get(key) for side in ("parent", "candidate")}
    rule = report.get("protected_checks", {}).get("inherited_bench", {})
    bench = pair(rule.get("measure", "longest_gentle_m"))
    evidence = {
        "fixed_ok": report["passed"], "claims_supported": report["claims_supported"],
        "lost_heads": report.get("lost_heads"), "bench_parent_m": bench["parent"],
        "bench_candidate_m": bench["candidate"], "bench_minimum_m": rule.get("value"),
        "target_measures": {i["measure"]: pair(i["measure"]) for i in claims.get("expect_measured", [])},
    }
    if "parent_heads" in report and "heads" in report:
        old = {r["head"]: r["first_corridor"] for r in report["parent_heads"]}
        new = {r["head"]: r["first_corridor"] for r in report["heads"]}
        if len(old) != len(report["parent_heads"]) or len(new) != len(report["heads"]) or old.keys() != new.keys():
            raise ValueError("Named branch identities differ between the two measurements.")
        drops = [h for h in old if old[h] is not None and new[h] is None]
        if set(drops) != set(report.get("lost_heads", [])):
            raise ValueError("Named head losses contradict the traced identities.")
        evidence.update(named_heads=len(new), parent_connected=sum(x is not None for x in old.values()),
                        candidate_connected=sum(x is not None for x in new.values()))
    card = make_card(candidate["defect"],candidate["visual"]["verdict"],evidence,candidate["visual"]["note"])
    if "original_c005_controls" in report:
        checks = report["checks"]
        card["verification"]["recovery_drainage"] = {
            "original_spill_paths_exact": checks["original_c005_spill_path_geometry_and_receivers"],
            "original_gully_membership_exact": checks["original_c005_gully_principal_membership_exact"],
            "original_controls": report["original_c005_controls"],
            "parent_gully_sample": {key: report["gully_membership"][key] for key in
                                    ("sample_count", "changed_memberships", "join_cells_changed")},
        }
    if candidate.get("tiebreak"):
        card["verification"]["tiebreak"] = candidate["tiebreak"]["note"]
    return card


def candidate_prompt(candidate, root):
    return render_card(candidate_card(candidate, root))

