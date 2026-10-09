"""Boundary-contract skeleton v1 (S8 plan Phase 3 starter; DT-01, R32).

Builds ONE PAIR-OWNED record for every v7 district adjacency across all
eleven sheets — the data structure that makes it impossible for a consumer
to default a join silently. Nothing here decides geology: each record
carries the audit worklist's suggested relation as a REVIEW CATEGORY only
(the audit's own caveat), an explicit `status: "unresolved"`, and explicit
null contract fields. Resolution (physical relationship, support mask,
metric width or justified sharp structure, shared ridge/drainage crossings,
tests) happens per record in later Phase 3 work, with OP-STRUCT evidence.

Join logic: v7 pairs are keyed by stable feature IDs; a worklist row
(v6 display IDs) matches every v7 pair whose two sides descend from that v6
pair (a split v6 instance maps to several v7 instances). v7 pairs with no
worklist row (recovered DT-02 components, split seams) get the worklist's
class-pair convention relation, marked derived. Worklist rows with no v7
pair are flagged for review (should be none, classes are byte-identical).
"""
import csv
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V7 = RF / "districts_20260920_v7"
WORKLIST = (PROJECT / "ChatGPT/physical_model/outputs/"
            "district_transition_audit_20260920_01/boundary_worklist.csv")
OUT = RF / "boundary_contracts_20260920_v1.json"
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
    wl_rows = []
    with open(WORKLIST, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            wl_rows.append(row)
    wl_by_pair = {}
    class_pair_relation = {}
    for r in wl_rows:
        key = (r["sheet"], tuple(sorted((r["a"], r["b"]))))
        wl_by_pair[key] = r
        ck = tuple(sorted((r["class_a"], r["class_b"])))
        class_pair_relation.setdefault(ck, {})
        rel = r["required_relation"]
        class_pair_relation[ck][rel] = class_pair_relation[ck].get(rel, 0) + 1
    conv = {ck: max(rels, key=rels.get)
            for ck, rels in class_pair_relation.items()}

    contracts = []
    matched_wl = set()
    for slug in SLUGS:
        rep = json.loads((V7 / f"{slug}_districts.json").read_text(
            encoding="utf-8"))
        by_id = {r["district_instance_id"]: r for r in rep["instances"]}
        for pr in rep["adjacency_pairs"]:
            ra, rb = by_id[pr["a"]], by_id[pr["b"]]
            v6key = None
            if pr["a_v6"] and pr["b_v6"] and pr["a_v6"] != pr["b_v6"]:
                v6key = (slug, tuple(sorted((pr["a_v6"], pr["b_v6"]))))
            wl = wl_by_pair.get(v6key) if v6key else None
            if wl is not None:
                matched_wl.add(v6key)
                category = wl["required_relation"]
                category_src = "audit worklist row (review category, NOT a " \
                               "geology determination)"
            else:
                ck = tuple(sorted((pr["class_a"], pr["class_b"])))
                category = conv.get(
                    ck, "same-family or novel pairing - review from scratch")
                category_src = ("derived from the worklist's class-pair "
                                "convention (new v7 pair: recovered "
                                "component, split seam, or corner-excluded "
                                "in the audit)")
            same_class = pr["class_a"] == pr["class_b"]
            contracts.append(dict(
                contract_id=hashlib.sha1(
                    f"{ra['stable_feature_id']}|{rb['stable_feature_id']}"
                    .encode()).hexdigest()[:12],
                sheet=slug,
                a=pr["a"], b=pr["b"],
                a_stable=ra["stable_feature_id"],
                b_stable=rb["stable_feature_id"],
                a_v6=pr["a_v6"], b_v6=pr["b_v6"],
                class_a=pr["class_a"], class_b=pr["class_b"],
                same_class=same_class,
                same_multipart_group=(ra.get("multipart_group") is not None
                                      and ra.get("multipart_group")
                                      == rb.get("multipart_group")),
                review_category=category,
                review_category_source=category_src,
                # the pair-owned contract, all explicit nulls until resolved:
                status="unresolved",
                physical_relationship=None,
                support_mask=None,
                metric_width_km=None,
                sharp_structure_justification=None,
                shared_crossings=None,       # ridge/drainage crossings
                tests=None,
                note=("same-class subdivision: ordinarily ONE continuous "
                      "structural/parameter field, no visible seam"
                      if same_class else None)))
    unmatched_wl = [dict(sheet=k[0], pair=list(k[1]),
                         relation=wl_by_pair[k]["required_relation"])
                    for k in wl_by_pair if k not in matched_wl]
    doc = dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority=("R32-2 step 3 / DT-01: one record per pair; no consumer "
                   "may default a join. Resolution requires OP-STRUCT "
                   "evidence + tests; exceptional structures go through the "
                   "R32-3 exception ledger."),
        provenance=dict(
            worklist=dict(path=str(WORKLIST.relative_to(PROJECT)),
                          sha256=sha256_file(WORKLIST), rows=len(wl_rows)),
            districts_v7={s: sha256_file(V7 / f"{s}_districts.json")
                          for s in SLUGS}),
        n_contracts=len(contracts),
        n_from_worklist=sum(1 for c in contracts
                            if "worklist row" in c["review_category_source"]),
        n_derived=sum(1 for c in contracts
                      if "derived" in c["review_category_source"]),
        n_same_class=sum(1 for c in contracts if c["same_class"]),
        worklist_rows_unmatched=unmatched_wl,
        contracts=contracts)
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(f"CONTRACTS_V1_OK: {len(contracts)} pair contracts "
          f"({doc['n_from_worklist']} worklist-matched, "
          f"{doc['n_derived']} convention-derived, "
          f"{doc['n_same_class']} same-class); "
          f"{len(unmatched_wl)} worklist rows unmatched")


if __name__ == "__main__":
    main()
