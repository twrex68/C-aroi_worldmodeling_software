"""Boundary contracts v2 — the Phase 3 RESOLUTION pass (R34-2; R32-2 step 3;
DT-01). Supersedes the v1 skeleton (preserved).

Each of the pair-owned records gains, from MEASURED evidence plus a
relationship policy grounded in the six audit review categories:

  physical_relationship  the join's physical explanation (explanation FIRST,
                         width second — audit rule). Same-class subdivisions
                         share one continuous field, no seam.
  support_mask           a NAMED policy: which partition classes the
                         transition may modify on each side. Range/lone
                         stamps, channels, lakes, fjords, authored passes,
                         corridors, margins and ocean are untouchable in
                         every policy; a quiet label never erases a lone
                         peak and a mountain label never fills a pass
                         (DT-06 rule carried into the contract).
  metric_width_km        [lo, hi] band from the relationship type, bounded
                         by measured available space (each side's mean depth
                         = instance area / shared boundary length; the band
                         never exceeds half the shallower side). Same-class
                         pairs get width 0. All inputs recorded.
  shared_crossings       measured at block-face granularity from partition
                         classes: channel, ridge (range/lone), authored
                         pass/corridor, and lake-contact faces, with shared
                         lake body IDs where lakes touch the boundary. These
                         seed Phase 4's required_connections (engine v4) and
                         the drainage-graph ports.
  tests                  the named gate list for the category (F5-corrected
                         metrics, engine v4 new-pit + connection gates,
                         no-seam artificial split for same-class, port
                         legality for water pairs).
  status                 "resolved", or "pending_opstruct" where the physical
                         model needs Phase 4 structural evidence (plateau
                         scarp sharpness, fault/block trend models, all D04?
                         pairs). OP-CARVE stays blocked until none are
                         pending. Audit-named first-review pairs carry
                         priority_review + the audit's note.

Consumers read contracts ONLY through cearoi_districts_loader_v1
(no-default rule); the terrain gate needs every pair of a sheet resolved.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V7 = RF / "districts_20260920_v7"
V1C = RF / "boundary_contracts_20260920_v1.json"
OUT = RF / "boundary_contracts_20260920_v2.json"
PART_V3 = RF / "partition_20260920_v3"
PART_V4 = RF / "partition_20260920_v4"          # polnaria only (R33-2)
SLUGS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
         "kal_ushar", "karas_guran", "kethara", "lp", "maris", "polnaria",
         "sironia"]
BLOCK = 96
MOUNTAIN = {"D01", "D02", "D03", "D04"}

# partition CLS codes (l3_partition_v1.py)
CLS_CHANNEL, CLS_LAKE, CLS_FJORD = 3, 2, 1
CLS_RANGE, CLS_LONE = 4, 5
CLS_PASS, CLS_CORRIDOR = 7, 9

SUPPORT_POLICIES = {
    "ordinary": dict(
        modifiable=["hill(6)", "valley(8)", "plain(12)"],
        untouchable=["ocean(0)", "fjord(1)", "lake(2)", "channel(3)",
                     "range(4)", "lone(5)", "pass_authored(7)",
                     "pass_corridor(9)", "rift(10)", "margin(11)"],
        note="slope/texture grading on unprotected ground only"),
    "structural": dict(
        modifiable=["hill(6)", "valley(8)", "plain(12)"],
        untouchable=["ocean(0)", "fjord(1)", "lake(2)", "channel(3)",
                     "range(4)", "lone(5)", "pass_authored(7)",
                     "pass_corridor(9)", "rift(10)", "margin(11)"],
        note="scarp/block expression on unprotected ground; stamp "
             "interiors and passes stay authored"),
    "water": dict(
        modifiable=["hill(6)", "valley(8)", "plain(12)"],
        untouchable=["ocean(0)", "fjord(1)", "lake(2)", "channel(3)",
                     "range(4)", "lone(5)", "pass_authored(7)",
                     "pass_corridor(9)", "rift(10)", "margin(11)"],
        note="landward grading only; every water pixel, level and ring "
             "keeps its identity; ports only where the annex allows"),
}

def category_rule(category):
    """Resolve the worklist's full category string to its rule."""
    if category.startswith("ordinary transition"):
        return CATEGORY_RULES["ordinary transition"]
    if category.startswith("same-family subdivision"):
        return CATEGORY_RULES["same-family subdivision"]
    if category.startswith("water-connected transition"):
        return CATEGORY_RULES["water-connected transition"]
    if category.startswith("coastal transition"):
        return CATEGORY_RULES["coastal transition"]
    if category.startswith("structure-dependent"):
        key = ("structure-dependent: fault/block"
               if "fault/block" in category
               else "structure-dependent: scarp/bedding")
        return CATEGORY_RULES[key]
    raise KeyError(f"unknown review category: {category!r}")


CATEGORY_RULES = {
    "ordinary transition": dict(
        support="ordinary", status="resolved",
        tests=["seam-normal sections stay within the band's slope envelope "
               "(no step)", "detail amplitude blends monotonically across "
               "the band", "no new interior pits in the boundary band "
               "(engine v4 step diagnostic)",
               "measured crossings stay connected (engine v4 "
               "required_connections)", "protected classes bit-exact"]),
    "same-family subdivision": dict(
        support="ordinary", status="resolved",
        tests=["identical-recipe artificial split produces NO measurable "
               "seam (F5 metric suite)", "one continuous structural/"
               "parameter/seed field spans both instances",
               "no new interior pits in the boundary band",
               "protected classes bit-exact"]),
    "water-connected transition": dict(
        support="water", status="resolved",
        tests=["shared body IDs keep one level per body (R12); rings "
               "crossed only at legal ports (annex contract)",
               "no automatic new inlets, outlets or captures",
               "measured channel crossings remain connected on the final "
               "bed (engine v4)", "protected classes bit-exact"]),
    "coastal transition": dict(
        support="water", status="resolved",
        tests=["coastline byte-preserved; no automatic new inlets",
               "landward relief grades within the band",
               "no new interior pits in the boundary band",
               "protected classes bit-exact"]),
    "structure-dependent: scarp/bedding": dict(
        support="structural", status="pending_opstruct",
        needs="OP-STRUCT: scarp evidence (sharp stays sharp ONLY with "
              "structure; otherwise ramp); shared bedding/ridge "
              "orientation field across the pair",
        tests=["scarp sharpness carries OP-STRUCT structural evidence or "
               "the join is a ramp", "scarp-base drainage continuity",
               "ridge/bedding orientation continuous across the join "
               "(tensor smoothing, no raw angle averaging)",
               "no new interior pits; protected classes bit-exact"]),
    "structure-dependent: fault/block": dict(
        support="structural", status="pending_opstruct",
        needs="OP-STRUCT: fault-block trend field shared across the pair; "
              "every basin floor gets a declared outlet or an authored "
              "sink entry",
        tests=["block trends continuous across the join",
               "no automatic closed basins (each declared or outlet-ed)",
               "range-front width honored", "no new interior pits; "
               "protected classes bit-exact"]),
}

# width bands (km): physical explanation FIRST (audit rule)
def width_band(class_a, class_b, category):
    ca, cb = sorted((class_a, class_b))
    if class_a == class_b and "subdivision" in category:
        return (0.0, 0.0, "same-family subdivision: no seam exists")
    if "fault/block" in category:
        return (2.0, 8.0, "fault-block range front: structurally sharp "
                          "mountain-basin steps over a narrow front")
    if "scarp" in category:
        return (1.0, 25.0, "plateau edge: 1-6 km scarp zone IF structure "
                           "supports it, else 10-25 km ramp (pending "
                           "OP-STRUCT)")
    if category.startswith("coastal"):
        return (2.0, 8.0, "coastal strip: landward grading off the "
                          "preserved coastline")
    if category.startswith("water-connected"):
        return (2.0, 10.0, "shore-banded: landward grading off the "
                           "preserved water identity")
    a_mnt, b_mnt = ca in MOUNTAIN, cb in MOUNTAIN
    if a_mnt and b_mnt:
        return (3.0, 12.0, "mountain-mountain: range character shifts "
                           "across a saddle/venation band")
    if a_mnt or b_mnt:
        if "D11" in (ca, cb):
            return (10.0, 30.0, "mountain front onto its own piedmont: "
                                "depositional apron grade")
        return (8.0, 25.0, "mountain front without drawn piedmont: slope "
                           "taper + drainage-density grade")
    if "D11" in (ca, cb):
        return (5.0, 20.0, "piedmont feathering into plain/lowland")
    if "D05" in (ca, cb) or "D08" in (ca, cb):
        return (5.0, 15.0, "upland/plateau country grading to lowland "
                           "texture")
    return (3.0, 10.0, "lowland-lowland: texture/drainage-density grade "
                       "only")


# audit per-continent first-review pairs (v6 display numbers)
PRIORITY_PAIRS = {
    ("arisca_ulthwain", frozenset({1, 3})):
        "AU collision front -> high-plain hinterland: ONE Y-system "
        "structure, outward drainage (audit first review; R31 addendum 2)",
    ("arisca_ulthwain", frozenset({18, 3})):
        "AU E018 D02 front -> E003 D08 high plain (audit first review)",
}
PRIORITY_RULES = [
    # (slug, predicate description, lambda(contract) -> note or None)
    ("karas_guran",
     lambda c: "D14" in (c["class_a"], c["class_b"]),
     "KG highland lakes -> authored receiving region: the ONLY current "
     "water contract; outlet to KG v1 D17 (R31, audit first review)"),
    ("lp",
     lambda c: {c["class_a"], c["class_b"]} == {"D15", "D13"}
     or {c["class_a"], c["class_b"]} == {"D15", "D14"},
     "LP northern fjordland against the freshwater Carrand system: "
     "fjordland does NOT open the lakes to the sea (R32-3; audit)"),
    ("lp",
     lambda c: "D06" in (c["class_a"], c["class_b"]),
     "LP basin-and-range pocket joins (round-5 relocation; audit E066/E067 "
     "first review)"),
    ("lp",
     lambda c: c["class_a"] in MOUNTAIN and c["class_b"] in MOUNTAIN
     and c["class_a"] != c["class_b"],
     "LP three-range continuity: one long interior system of three types - "
     "the joins are range-to-range, not seams (round 5; audit first "
     "review)"),
    ("kethara",
     lambda c: "D06" in (c["class_a"], c["class_b"]),
     "SW Kethara D06 transition (audit first review)"),
    ("kal_ushar",
     lambda c: "D06" in (c["class_a"], c["class_b"]),
     "NW Kal Ushar D06 meeting uplands/plain: coherent fault trends, "
     "piedmont, documented outlets (audit first review)"),
    ("ela_tarem",
     lambda c: "water" in c["review_category"]
     or "coastal" in c["review_category"],
     "preserve the ET-61 lake-to-sea route across the district system and "
     "its protected throat (R22-2; audit first review)"),
    ("polnaria",
     lambda c: True,
     "Polnaria: native azeq geometry; ice/bed distinction preserved; "
     "existing R6/R8 flattening untouched (audit first review)"),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def block_any(a, code_set):
    H, W = a.shape
    Hb, Wb = H // BLOCK, W // BLOCK
    m = np.isin(a[:Hb * BLOCK, :Wb * BLOCK], list(code_set))
    return m.reshape(Hb, BLOCK, Wb, BLOCK).any(axis=(1, 3))


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    v1 = json.loads(V1C.read_text(encoding="utf-8"))
    by_key = {}
    for c in v1["contracts"]:
        by_key.setdefault(c["sheet"], []).append(dict(c))

    provenance = dict(contracts_v1=sha256_file(V1C))
    n_res = n_pend = n_prio = 0
    out_contracts = []
    for slug in SLUGS:
        part_dir = PART_V4 if slug == "polnaria" else PART_V3
        pz = np.load(part_dir / f"{slug}_partition.npz", allow_pickle=False)
        cls, lake_id = pz["cls"], pz["lake_id"]
        z7 = np.load(V7 / f"{slug}_districts.npz", allow_pickle=False)
        inst, area_blk = z7["instance"], z7["area_blk_km2"].astype(np.float64)
        rep7 = json.loads((V7 / f"{slug}_districts.json").read_text(
            encoding="utf-8"))
        nid_of = {r["district_instance_id"]:
                  int(r["district_instance_id"].split("E")[-1])
                  for r in rep7["instances"]}
        area_of = {r["district_instance_id"]:
                   float(r["geometry"]["area_km2"])
                   for r in rep7["instances"]}
        provenance[f"{slug}_partition"] = sha256_file(
            part_dir / f"{slug}_partition.npz")
        provenance[f"{slug}_districts_v7"] = sha256_file(
            V7 / f"{slug}_districts.npz")

        chan_b = block_any(cls, {CLS_CHANNEL})
        ridge_b = block_any(cls, {CLS_RANGE, CLS_LONE})
        pass_b = block_any(cls, {CLS_PASS, CLS_CORRIDOR})
        lake_b = block_any(cls, {CLS_LAKE})
        face_km = np.sqrt(area_blk)          # near-square blocks (recorded)

        # face lists per pair
        faces = {}
        Hb, Wb = inst.shape
        for (sh_a, sh_b, dy, dx) in ((inst[:-1], inst[1:], 1, 0),
                                     (inst[:, :-1], inst[:, 1:], 0, 1)):
            mm = (sh_a > 0) & (sh_b > 0) & (sh_a != sh_b)
            ys, xs = np.nonzero(mm)
            for y, x in zip(ys.tolist(), xs.tolist()):
                u, v = int(sh_a[y, x]), int(sh_b[y, x] if dx == 0
                                            else sh_b[y, x])
                v = int(inst[y + dy, x + dx])
                key = (min(u, v), max(u, v))
                faces.setdefault(key, []).append((y, x, y + dy, x + dx))

        for c in by_key.get(slug, []):
            u, v = nid_of[c["a"]], nid_of[c["b"]]
            fl = faces.get((min(u, v), max(u, v)), [])
            blen = float(sum(0.5 * (face_km[a1, b1] + face_km[a2, b2])
                             for (a1, b1, a2, b2) in fl))
            crossings = dict(channel=[], ridge=[], authored_pass=[],
                             lake_contact=[])
            lake_ids = set()
            for (a1, b1, a2, b2) in fl:
                both = lambda g: bool(g[a1, b1] and g[a2, b2])
                if both(chan_b):
                    crossings["channel"].append([a1, b1, a2, b2])
                if both(ridge_b):
                    crossings["ridge"].append([a1, b1, a2, b2])
                if both(pass_b):
                    crossings["authored_pass"].append([a1, b1, a2, b2])
                if both(lake_b):
                    crossings["lake_contact"].append([a1, b1, a2, b2])
                    for (yy, xx) in ((a1, b1), (a2, b2)):
                        w = lake_id[yy * BLOCK:(yy + 1) * BLOCK,
                                    xx * BLOCK:(xx + 1) * BLOCK]
                        lake_ids |= set(np.unique(w[w > 0]).tolist())

            rule = category_rule(c["review_category"])
            lo, hi, why = width_band(c["class_a"], c["class_b"],
                                     c["review_category"])
            depth_a = area_of[c["a"]] / blen if blen else None
            depth_b = area_of[c["b"]] / blen if blen else None
            if blen and lo > 0:
                cap = 0.5 * min(depth_a, depth_b)
                hi_eff = round(min(hi, max(cap, lo)), 2)
                lo_eff = round(min(lo, hi_eff), 2)
            else:
                lo_eff, hi_eff = lo, hi
            status = rule["status"]
            needs = rule.get("needs")
            if "D04" in (c["class_a"], c["class_b"]):
                status = "pending_opstruct"
                needs = ((needs + "; ") if needs else "") + \
                    "D04? trellis is a CANDIDATE: class itself confirms "\
                    "with the OP-STRUCT plates (R31/handoff)"
            prio = PRIORITY_PAIRS.get(
                (slug, frozenset(int(x.split("E")[-1])
                                 for x in (c["a_v6"], c["b_v6"])
                                 if x)) if c["a_v6"] and c["b_v6"] else None)
            notes = [prio] if prio else []
            for (ps, pred, note) in PRIORITY_RULES:
                if ps == slug and pred(c):
                    notes.append(note)
            if c.get("same_class") and c.get("note"):
                notes.append(c["note"])
            if slug == "karas_guran" and "D07" in (c["class_a"],
                                                   c["class_b"]):
                notes.append("KG D07 is an ORDINARY rift class: it never "
                             "imports LP's canonical Riftlands anomaly "
                             "(R16-2, R32-3)")
            n_res += status == "resolved"
            n_pend += status != "resolved"
            n_prio += bool(notes)
            c.update(
                status=status,
                physical_relationship=why,
                support_mask=dict(policy=rule["support"],
                                  **SUPPORT_POLICIES[rule["support"]]),
                metric_width_km=dict(
                    type_band=[lo, hi], effective=[lo_eff, hi_eff],
                    basis=why,
                    inputs=dict(boundary_len_km=round(blen, 2),
                                depth_a_km=(round(depth_a, 2)
                                            if depth_a else None),
                                depth_b_km=(round(depth_b, 2)
                                            if depth_b else None),
                                face_len="sqrt(block area) approximation"),
                    rule="band capped at half the shallower side's mean "
                         "depth (area / shared boundary length)"),
                shared_crossings=dict(
                    granularity="block faces (96 px); native ports come "
                                "from the Phase 4 drainage graph",
                    n_faces=len(fl),
                    **{k: dict(n=len(vv), faces=vv)
                       for k, vv in crossings.items()},
                    shared_lake_body_ids=sorted(int(i) for i in lake_ids)),
                tests=rule["tests"],
                pending_evidence=needs,
                priority_review=(notes or None),
                sharp_structure_justification=(
                    None if "structure" not in rule["support"] else
                    "pending OP-STRUCT (no sharpness without evidence)"))
            out_contracts.append(c)

    doc = dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority=("R34-2 (Phase 3 ordered) on R32-1/R32-2; v1 skeleton "
                   "resolved with measured crossings/widths; "
                   "structure-dependent and D04 pairs pending OP-STRUCT; "
                   "OP-CARVE blocked until zero pending"),
        provenance=provenance,
        n_contracts=len(out_contracts), n_resolved=n_res,
        n_pending_opstruct=n_pend, n_priority_review=n_prio,
        support_policies=SUPPORT_POLICIES,
        contracts=out_contracts)
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(f"CONTRACTS_V2_OK: {len(out_contracts)} contracts - "
          f"{n_res} resolved, {n_pend} pending_opstruct, "
          f"{n_prio} carry priority notes")


if __name__ == "__main__":
    main()
