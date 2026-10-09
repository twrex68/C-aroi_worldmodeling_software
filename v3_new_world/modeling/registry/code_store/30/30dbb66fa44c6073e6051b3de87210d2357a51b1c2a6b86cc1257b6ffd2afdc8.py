"""Boundary contracts v3 — evidence resolution of the pending pairs
(Phase 4 close-out; R34-2). Consumes OP-STRUCT v1's measured pair evidence:

- SCARP pairs (plateau edges): resolved. Sharp where the frozen v13 built a
  real uplift step (>= 300 m = 2x R19 hill variance; the OP-STRUCT basis),
  with the 1-6 km scarp band; otherwise a 10-25 km ramp. The evidence
  values ride on the record as sharp_structure_justification.
- FAULT pairs (D06 margins): resolved. The shared tensor trend field
  exists (opstruct npz); the record carries both boundary-band strikes and
  their continuity. Basin-outlet accounting stays a listed TEST (engine v4
  no-automatic-closed-basin gate), not a default.
- D04? pairs: NOT resolved here - status "pending_author_d04". The class
  itself is a candidate; the author confirms at the OP-STRUCT plates (R31).
  Nothing mechanical may close an author decision.

Everything else carries v2 unchanged. v2 preserved.
"""
import hashlib
import json
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V2 = RF / "boundary_contracts_20260920_v2.json"
OPS = RF / "opstruct_20260920_v1"
OUT = RF / "boundary_contracts_20260920_v3.json"
SLUGS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
         "kal_ushar", "karas_guran", "kethara", "lp", "maris", "polnaria",
         "sironia"]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    doc = json.loads(V2.read_text(encoding="utf-8"))
    ev_by_id = {}
    prov = dict(contracts_v2=sha256_file(V2))
    for slug in SLUGS:
        sj = OPS / f"{slug}_struct.json"
        srep = json.loads(sj.read_text(encoding="utf-8"))
        prov[f"{slug}_opstruct"] = sha256_file(sj)
        for e in srep["pending_pair_evidence"]:
            ev_by_id[e["contract_id"]] = e
    n_scarp_sharp = n_scarp_ramp = n_fault = n_d04 = n_noev = 0
    for c in doc["contracts"]:
        if c["status"] != "pending_opstruct":
            continue
        e = ev_by_id.get(c["contract_id"])
        if e is None:
            c["status"] = "pending_no_evidence"
            c["pending_evidence"] = ((c.get("pending_evidence") or "") +
                                     "; NO boundary band found by OP-STRUCT "
                                     "- inspect manually").strip("; ")
            n_noev += 1
            continue
        c["opstruct_evidence"] = e
        if e["kind"] == "d04":
            c["status"] = "pending_author_d04"
            c["pending_evidence"] = ("author confirms/corrects the D04? "
                                     "class at the OP-STRUCT plates (R31); "
                                     "fabric evidence attached")
            n_d04 += 1
        elif e["kind"] == "scarp":
            c["status"] = "resolved"
            c["pending_evidence"] = None
            if e["recommendation"] == "sharp-scarp-supported":
                c["physical_relationship"] = (
                    "plateau SCARP - structurally supported: the frozen "
                    f"v13 built an uplift step of {e['uplift_step_m']} m "
                    "across this pair (>= 300 m = 2x R19 hill variance)")
                c["metric_width_km"]["effective"] = [1.0, 6.0]
                c["sharp_structure_justification"] = e
                n_scarp_sharp += 1
            else:
                c["physical_relationship"] = (
                    "plateau RAMP - no built uplift step at this pair "
                    f"(measured {e['uplift_step_m']} m < 300 m); the edge "
                    "grades over the ramp band")
                c["metric_width_km"]["effective"] = [10.0, 25.0]
                c["sharp_structure_justification"] = None
                n_scarp_ramp += 1
        elif e["kind"] == "fault":
            c["status"] = "resolved"
            c["pending_evidence"] = None
            c["physical_relationship"] = (
                "fault-block range front: shared tensor trend field "
                f"(boundary strikes {e['boundary_theta_a_deg']} / "
                f"{e['boundary_theta_b_deg']} deg native, continuity "
                f"{e['orientation_continuity_deg']} deg); basins floor-"
                "graded with declared outlets (test-gated, never default)")
            c["sharp_structure_justification"] = e
            n_fault += 1
    doc.update(
        producer=Path(__file__).name, date=str(date.today()),
        authority=(doc["authority"] +
                   " || v3: pending pairs resolved from OP-STRUCT v1 "
                   "measured evidence (R34-2 Phase 4); D04 pairs await the "
                   "author's plate confirmations"),
        provenance={**doc["provenance"], **prov},
        n_resolved=sum(1 for c in doc["contracts"]
                       if c["status"] == "resolved"),
        n_pending_opstruct=0,
        n_pending_author_d04=n_d04,
        n_pending_no_evidence=n_noev)
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(f"CONTRACTS_V3_OK: {doc['n_resolved']}/{doc['n_contracts']} "
          f"resolved (scarp: {n_scarp_sharp} sharp + {n_scarp_ramp} ramp; "
          f"fault: {n_fault}); {n_d04} pending_author_d04; "
          f"{n_noev} pending_no_evidence")


if __name__ == "__main__":
    main()
