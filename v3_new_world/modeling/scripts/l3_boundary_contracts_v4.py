"""Boundary contracts v4 — closes the last 8 pairs under R35-4 (LP-E008
D04? -> D02 collision front, subduction mechanism authored). With the D04
question answered by the author, each pair resolves under its real class
semantics using the OP-STRUCT evidence already on the record:

  E008-D08 pairs   plateau-side rule: sharp scarp iff the measured uplift
                   step >= 300 m (2x R19 hill variance), else ramp.
  E008-D09 pairs   ordinary mountain-front transition (8-25 km taper).
  E008-E052 (D02)  range-to-range join inside the ONE long interior system
                   (author round 5) - mountain-mountain band, continuity
                   priority note kept; NOT an administrative no-seam split.
  E008-D06 pairs   fault-block range front with the measured boundary
                   strikes/continuity.

576/576 resolved. v3 preserved.
"""
import hashlib
import json
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V3C = RF / "boundary_contracts_20260920_v3.json"
OUT = RF / "boundary_contracts_20260920_v4.json"
V8 = RF / "districts_20260920_v8/lp_districts.json"
MECH = ("R35-4: Lishan subducting WEST under Palantine (west-dipping "
        "continental subduction) - LP-E008 is D02 collision front")
SHARP_M = 300.0


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    doc = json.loads(V3C.read_text(encoding="utf-8"))
    n = dict(scarp_sharp=0, scarp_ramp=0, ordinary=0, range_range=0,
             fault=0)
    for c in doc["contracts"]:
        if c["status"] != "pending_author_d04":
            continue
        assert "LP-E008" in (c["a"], c["b"])
        other_cls = c["class_b"] if c["a"] == "LP-E008" else c["class_a"]
        if c["a"] == "LP-E008":
            c["class_a"] = "D02"
        else:
            c["class_b"] = "D02"
        e = c.get("opstruct_evidence", {})
        c["status"] = "resolved"
        c["pending_evidence"] = None
        c["priority_review"] = (c.get("priority_review") or []) + [MECH]
        if other_cls == "D08":
            step = float(e.get("uplift_step_m", 0.0))
            if step >= SHARP_M:
                c["physical_relationship"] = (
                    "collision front against plateau country - SCARP "
                    f"supported (uplift step {step} m >= {SHARP_M})")
                c["metric_width_km"]["effective"] = [1.0, 6.0]
                c["sharp_structure_justification"] = e
                n["scarp_sharp"] += 1
            else:
                c["physical_relationship"] = (
                    "collision front grading onto plateau country - ramp "
                    f"(measured uplift step {step} m < {SHARP_M})")
                c["metric_width_km"]["effective"] = [10.0, 25.0]
                c["sharp_structure_justification"] = None
                n["scarp_ramp"] += 1
        elif other_cls == "D09":
            c["physical_relationship"] = (
                "mountain front without drawn piedmont: slope taper + "
                "drainage-density grade (subduction-front foothills)")
            c["metric_width_km"]["effective"] = [8.0, 25.0]
            n["ordinary"] += 1
        elif other_cls == "D02":
            c["physical_relationship"] = (
                "range-to-range join inside the ONE long interior system "
                "(three authored ranges, round 5): character shifts across "
                "a saddle/venation band; ridge identity continuous "
                f"(boundary strikes {e.get('boundary_theta_a_deg')}/"
                f"{e.get('boundary_theta_b_deg')} deg, continuity "
                f"{e.get('orientation_continuity_deg')} deg)")
            c["metric_width_km"]["effective"] = [3.0, 12.0]
            n["range_range"] += 1
        elif other_cls == "D06":
            c["physical_relationship"] = (
                "fault-block range front off the collision system: shared "
                f"tensor trend (strikes {e.get('boundary_theta_a_deg')}/"
                f"{e.get('boundary_theta_b_deg')} deg, continuity "
                f"{e.get('orientation_continuity_deg')} deg); basins "
                "floor-graded with declared outlets (test-gated)")
            c["metric_width_km"]["effective"] = [2.0, 8.0]
            c["sharp_structure_justification"] = e
            n["fault"] += 1
    doc.update(
        producer=Path(__file__).name, date=str(date.today()),
        authority=doc["authority"] + " || v4: R35-4 closes the D04 pairs - "
                                     "ALL 576 RESOLVED",
        provenance={**doc["provenance"],
                    "contracts_v3": sha256_file(V3C),
                    "districts_v8_lp": sha256_file(V8)},
        n_resolved=sum(1 for c in doc["contracts"]
                       if c["status"] == "resolved"),
        n_pending_author_d04=0)
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    assert doc["n_resolved"] == doc["n_contracts"] == 576
    print(f"CONTRACTS_V4_OK: 576/576 resolved ({n})")


if __name__ == "__main__":
    main()
