"""Districts v7 — the DT-audit mapping-repair generation (R32-1/R32-2, S8 plan
Phase 1). SURGICAL on v6: the class raster is preserved BYTE-IDENTICAL to
districts_20260920_v6 (author-reviewed candidate, R31-5); this generation
repairs the mapping defects around it:

  DT-02  every classified block gets an instance (sub-4-block components become
         records); complete native-domain coverage: every land_final pixel is
         either in a covered block, or in an explicit uncovered component
         assigned along land adjacency (never across water), or an island /
         artifact-suspect record. Partial edge blocks (beyond the floor-crop
         coarse extent) are covered by the same component accounting.
  DT-06  instances are 8-connected: every v6 instance is relabeled by connected
         component; former multipart instances become explicit records sharing
         a multipart_group.
  DT-07  true per-block latitude (full affine via NativeTransform / PolnariaAzeq
         — no center-column proxy, no flat −75° Polnaria); the ~50% glacial
         default recomputed as an AREA-weighted overlay (author designations
         always first; closest-feasible share; seeded on stable IDs). Cold-proxy
         CLASS disagreements (the v2 fjord rule) are FLAGGED for author review,
         not silently changed.
  DT-08  the blanket Kethara "volcanic arc" note is replaced by an explicit
         arc_evidence: "pending L2 footprint" — D03 authorizes a cordillera
         recipe only, no volcanic construction authority.
  DT-09  sha256 provenance for every input, mandatory-input refusal, stable
         feature IDs (geometry-hash) distinct from display numbering, full
         v1/v3/v4/v5/v6 parent chain per instance.

Toward DT-01: contract fields become explicit contract_status="pending" and the
per-sheet adjacency pair table is persisted (joinable to the audit's 552-pair
boundary worklist via v6 display IDs). Consumers must use
cearoi_districts_loader_v1.py, which refuses pending contracts for terrain use.

Artifact-suspect test for uncovered components (Polnaria circular traces):
half-thickness <= 3 px, the ADQ-12 measurement (disc-rim ring <= 3 px vs real
stamps' 5-14). Suspects are flagged, never labeled as land districts.
"""
import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_native_geom_v1 as G
import cearoi_seeds_v1 as SS

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PART = RF / "partition_20260920_v3"
GEN = RF / "heights_v13_20260920_v3"
REFIT = RF / "c1/refit_drymatched_20260918"
POLN_FIT = RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"
CORR = RF / "district_author_corrections_v1.json"
V1D = RF / "districts_20260920_v1"
V3D = RF / "districts_20260920_v3"
V4D = RF / "districts_20260920_v4"
V5D = RF / "districts_20260920_v5"
V6D = RF / "districts_20260920_v6"
OUT = RF / "districts_20260920_v7"
PUB = PROJECT / "Review/overlays and ai output"
AUDIT = (PROJECT / "ChatGPT/physical_model/outputs/"
         "district_transition_audit_20260920_01/audit_results.json")
BLOCK = 96
S8 = np.ones((3, 3), bool)
PROJECT_SEED = 20260918

CLASSES = {
    0: ("water", (205, 218, 228)),
    1: ("D01 alpine/branching massif", (140, 90, 60)),
    2: ("D04? trellis candidate (structure TBD)", (185, 125, 75)),
    3: ("D05 rounded dissected uplands", (196, 168, 120)),
    4: ("D07 rift highlands / lake corridor", (150, 60, 130)),
    5: ("D08 plateau/escarpment country", (220, 170, 90)),
    6: ("D09 quiet veined plain", (188, 208, 150)),
    7: ("D13 lake-rich lowland (glacial where noted)", (110, 170, 200)),
    8: ("D15 fjord coast", (90, 130, 170)),
    9: ("D16 rocky coastal mosaic", (150, 150, 130)),
    10: ("D02 collision front + hinterland", (110, 60, 50)),
    11: ("D03 marginal cordillera (arc where noted)", (150, 110, 45)),
    12: ("D11 mountain-front piedmont", (214, 194, 150)),
    13: ("D12 intermontane floor", (170, 196, 160)),
    14: ("D14 highland lake system", (60, 150, 150)),
    15: ("D17 river-mouth / lake-margin lowland", (205, 215, 120)),
    16: ("D06 fault-block basin and range", (175, 130, 110)),
}
D_OF = {1: "D01", 2: "D04", 3: "D05", 4: "D07", 5: "D08", 6: "D09", 7: "D13",
        8: "D15", 9: "D16", 10: "D02", 11: "D03", 12: "D11", 13: "D12",
        14: "D14", 15: "D17", 16: "D06"}

ARC_NOTE_OLD = "volcanic arc (L2 Kethara north-coast)"
ARC_NOTE_NEW = ("arc candidate - pending explicit L2 arc feature ID + footprint "
                "(DT-08, R32); D03 authorizes a cordillera recipe only, no "
                "volcanic construction authority")
AUTO_GLACIAL_MARK = "cold-latitude default"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def block_reduce(a, f=np.mean):
    H, W = a.shape
    Hb, Wb = H // BLOCK, W // BLOCK
    return f(a[:Hb * BLOCK, :Wb * BLOCK]
             .reshape(Hb, BLOCK, Wb, BLOCK), axis=(1, 3))


def stable_id(slug, dcode, ys, xs):
    """Geometry-hash feature ID, independent of display numbering (DT-09)."""
    payload = f"{slug}|{dcode}|" + ",".join(
        f"{int(y)}:{int(x)}" for y, x in
        sorted(zip(ys.tolist(), xs.tolist())))
    return hashlib.sha1(payload.encode()).hexdigest()[:12]


def block_latitudes(slug, Hb, Wb, W_native):
    """True per-BLOCK-center latitude (DT-07: full affine / azeq, both axes)."""
    yc = (np.arange(Hb, dtype=np.float64) + 0.5) * BLOCK - 0.5
    xc = (np.arange(Wb, dtype=np.float64) + 0.5) * BLOCK - 0.5
    if slug == "polnaria":
        az = G.PolnariaAzeq.from_json(POLN_FIT)
        yy, xx = np.meshgrid(yc, xc, indexing="ij")
        lat = az.lat(yy, xx)
        area = az.cell_area_km2(yy, xx) * BLOCK * BLOCK
        return lat.astype(np.float64), area.astype(np.float64)
    nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    lat = c0 + np.add.outer(cy * yc, cx * xc)
    area = nt.cell_area_km2(lat) * BLOCK * BLOCK
    return lat, area


def old_cold_rows(slug, Hb, Wb, W_native):
    """The DEFECTIVE v2 proxy, reproduced for the disagreement report only."""
    if slug == "polnaria":
        return np.full((Hb, Wb), True)          # flat -75 => always "cold"
    nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    lat_row = c0 + cy * (np.arange(Hb) + 0.5) * BLOCK + cx * (W_native / 2)
    return (np.abs(lat_row)[:, None] > 55.0) * np.ones((1, Wb), bool)


def authored_fjord_mask(slug, Hb, Wb, landb, coastfrac, d, v1b, corr):
    """Author-directed fjord regions (never flagged as cold-proxy artifacts)."""
    m = np.zeros((Hb, Wb), bool)
    if slug == "kethara":
        band_rows = []
        for vid in (34, 36, 12, 29, 30):
            ys, _ = np.nonzero(v1b == vid)
            if len(ys):
                band_rows.append(int(ys.max()))
        if band_rows:
            rmax = max(band_rows) + 1
            m |= (np.arange(Hb)[:, None] <= rmax) & landb & (coastfrac > 0.010)
    if slug == "kal_torith":
        b8, b6 = np.nonzero(v1b == 8), np.nonzero(v1b == 6)
        if len(b8[0]) and len(b6[0]):
            r0 = min(b8[0].min(), b6[0].min())
            r1 = max(b8[0].max(), b6[0].max())
            c0_ = min(b8[1].min(), b6[1].min())
            c1_ = max(b8[1].max(), b6[1].max())
            box = np.zeros((Hb, Wb), bool)
            box[r0:r1 + 1, c0_:c1_ + 1] = True
            m |= box & landb & (coastfrac > 0.012)
    if slug == "lp":
        depth = 3.0 + 4.0 * np.exp(-(((np.arange(Wb) - 49.0) / 13.0) ** 2))
        for x in range(Wb):
            rows = np.nonzero(landb[:, x])[0]
            if len(rows):
                r0 = rows[0]
                m[r0:r0 + int(round(depth[x])), x] = True
        if (V4D / "lp_districts.npz").exists():
            v4_inst = np.load(V4D / "lp_districts.npz",
                              allow_pickle=False)["instance"]
            for o in corr.get("v4_instance_overrides", []):
                if o["sheet"] == "lp" and o["class"] == "D15":
                    m |= v4_inst == o["v4_instance"]
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    a = ap.parse_args()
    slug = a.slug
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / f"{slug}_districts.json").exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists - new generation")

    # ---- DT-09: mandatory inputs, hashed; refuse on ANY missing ------------------
    inputs = {
        "partition": PART / f"{slug}_partition.npz",
        "heights_aux": GEN / f"{slug}_elev_v13_aux.npz",
        "corrections": CORR,
        "districts_v1": V1D / f"{slug}_districts.npz",
        "districts_v6_npz": V6D / f"{slug}_districts.npz",
        "districts_v6_json": V6D / f"{slug}_districts.json",
        "generator_source": Path(__file__),
    }
    if slug == "polnaria":
        inputs["polnaria_fit"] = POLN_FIT
    else:
        inputs["transform"] = REFIT / slug / "candidate_transform.json"
    # correction-round rasters are MANDATORY where any correction targets them
    corr = json.loads(CORR.read_text(encoding="utf-8"))
    for gen_dir, key, ov_keys in ((V3D, "districts_v3",
                                   ("v3_instance_overrides",
                                    "v3_region_directives")),
                                  (V4D, "districts_v4",
                                   ("v4_instance_overrides",
                                    "v4_region_directives")),
                                  (V5D, "districts_v5",
                                   ("v5_region_directives",))):
        needed = any(o.get("sheet") == slug
                     for k in ov_keys for o in corr.get(k, []))
        if needed:
            inputs[key] = gen_dir / f"{slug}_districts.npz"
    missing = [k for k, p in inputs.items() if not Path(p).exists()]
    if missing:
        raise SystemExit(f"REFUSED (DT-09): mandatory inputs missing: {missing}")
    provenance = {k: dict(path=str(Path(p).relative_to(PROJECT)),
                          sha256=sha256_file(Path(p)))
                  for k, p in inputs.items()}

    # ---- load ---------------------------------------------------------------------
    p = np.load(inputs["partition"], allow_pickle=False)
    land = p["land_final"].astype(bool)
    Hn, Wn = land.shape
    aux = np.load(inputs["heights_aux"], allow_pickle=False)
    treat = aux["treat"]
    v6z = np.load(inputs["districts_v6_npz"], allow_pickle=False)
    d, inst6 = v6z["district"], v6z["instance"]
    Hb, Wb = d.shape
    v6rep = json.loads((V6D / f"{slug}_districts.json").read_text(
        encoding="utf-8"))
    v6rec_by_nid = {int(r["district_instance_id"].split("E")[-1]): r
                    for r in v6rep["instances"]}
    v1b = np.load(inputs["districts_v1"], allow_pickle=False)["instance"]
    parent_rasters = {"v1": v1b}
    for key, tag in (("districts_v3", "v3"), ("districts_v4", "v4"),
                     ("districts_v5", "v5")):
        if key in inputs:
            parent_rasters[tag] = np.load(inputs[key],
                                          allow_pickle=False)["instance"]

    lat_blk, area_blk = block_latitudes(slug, Hb, Wb, Wn)

    # ---- DT-02 + DT-06: connected instances covering every classified block ------
    inst = np.zeros((Hb, Wb), np.int32)
    recs = []
    nid = 0

    def add_record(mask_blocks, ccode, v6_nid, part_idx, n_parts, recovered):
        nonlocal nid
        ys, xs = np.nonzero(mask_blocks)
        nid += 1
        inst[ys, xs] = nid
        v6rec = v6rec_by_nid.get(v6_nid) if v6_nid else None
        note = v6rec["note"] if v6rec else None
        arc_evidence = None
        if note and ARC_NOTE_OLD in note:
            note = note.replace(ARC_NOTE_OLD, "").strip("; ") or None
            arc_evidence = ARC_NOTE_NEW
        # auto glacial notes are recomputed below; strip them here
        if note and AUTO_GLACIAL_MARK in note:
            parts = [s for s in note.split("; ")
                     if AUTO_GLACIAL_MARK not in s]
            note = "; ".join(parts) or None
        parents = {}
        for tag, ras in parent_rasters.items():
            bc = np.bincount(ras[ys, xs].ravel())
            parents[tag] = int(bc.argmax()) if bc.size else 0
        cold_area = float(area_blk[ys, xs][
            np.abs(lat_blk[ys, xs]) > 55.0].sum())
        recs.append(dict(
            district_instance_id=f"{slug.upper()}-E{nid:03d}",
            stable_feature_id=stable_id(slug, D_OF[ccode], ys, xs),
            class_id=D_OF[ccode],
            status="derived_candidate_v7",
            v6_display_id=(f"{slug.upper()}-E{v6_nid:03d}" if v6_nid else None),
            v6_instance=v6_nid,
            multipart_group=(f"{slug.upper()}-E{v6_nid:03d}"
                             if (v6_nid and n_parts > 1) else None),
            part_index=(part_idx if n_parts > 1 else None),
            recovered_dt02=recovered,
            parents=parents,
            note=note,
            arc_evidence=arc_evidence,
            domain="land bed",
            geometry=dict(block_px=BLOCK, n_blocks=int(len(ys)),
                          bbox_blocks=[int(ys.min()), int(xs.min()),
                                       int(ys.max()), int(xs.max())],
                          area_km2=round(float(area_blk[ys, xs].sum()), 1),
                          cold_area_km2=round(cold_area, 1),
                          mean_lat=round(float(
                              np.average(lat_blk[ys, xs],
                                         weights=area_blk[ys, xs])), 3)),
            authority=("v6 (R31 rounds 1-5) footprint; v7 = DT mapping repairs "
                       "(R32)"),
            glacial=False,
            physical_parameters=None, structure=None,
            water_contract=(v6rec or {}).get("water_contract"),
            boundary_contract=None, validation=None,
            contract_status="pending"))
        return recs[-1]

    # existing v6 instances, split into 8-connected parts (DT-06)
    for v6_nid in sorted(v6rec_by_nid):
        mask = inst6 == v6_nid
        if not mask.any():
            continue
        lab, n = ndimage.label(mask, S8)
        order = sorted(range(1, n + 1),
                       key=lambda i: (int(np.nonzero(lab == i)[0].min()),
                                      int(np.nonzero(lab == i)[1].min())))
        ccode = int(np.bincount(d[mask].ravel()).argmax())
        for k, i in enumerate(order):
            add_record(lab == i, ccode, v6_nid, k, n, recovered=False)

    # classified blocks with no v6 instance (DT-02): every component a record
    recovered_blocks = 0
    for c in range(1, 17):
        gap = (d == c) & (inst6 == 0)
        if not gap.any():
            continue
        lab, n = ndimage.label(gap, S8)
        for i in range(1, n + 1):
            m = lab == i
            recovered_blocks += int(m.sum())
            add_record(m, c, None, 0, 1, recovered=True)

    assert not ((d > 0) & (inst == 0)).any(), "DT-02: classified block w/o instance"

    # ---- DT-07: glacial overlay, area-weighted, author-first, closest share ------
    glacial_report = dict(directive=corr["glacial_default"]["directive"])
    d13 = [r for r in recs if r["class_id"] == "D13"]
    authored = [r for r in d13 if r["note"] and "glacial" in r["note"].lower()
                and "author" in r["note"].lower()]
    for r in authored:
        r["glacial"] = True          # author designation wins at ANY latitude
    pool = [r for r in d13 if r not in authored
            and r["geometry"]["cold_area_km2"] > 0.0]
    total_cold = sum(r["geometry"]["cold_area_km2"] for r in d13)
    got = sum(r["geometry"]["cold_area_km2"] for r in authored)
    if total_cold > 0:
        pool.sort(key=lambda r: SS.feature_seed(
            PROJECT_SEED, slug, "glacial50", r["stable_feature_id"]))
        for r in pool:
            w = r["geometry"]["cold_area_km2"]
            # closest-feasible: add only if it brings the share nearer 0.5
            if abs((got + w) / total_cold - 0.5) <= abs(got / total_cold - 0.5):
                r["glacial"] = True
                got += w
    for r in recs:
        if r["glacial"] and not (r["note"] and "glacial" in
                                 (r["note"] or "").lower()):
            r["note"] = ((r["note"] + "; ") if r["note"] else "") + \
                "glacial lake region (R32 corrected cold-AREA default)"
    glacial_report.update(
        cold_d13_area_km2=round(total_cold, 1),
        glacial_area_km2=round(got, 1),
        share=(round(got / total_cold, 4) if total_cold else None),
        authored=[r["district_instance_id"] for r in authored],
        selected=[r["district_instance_id"] for r in recs
                  if r["glacial"] and r not in authored])
    glacial_blk = np.zeros((Hb, Wb), bool)
    for r in recs:
        if r["glacial"]:
            m = inst == int(r["district_instance_id"].split("E")[-1])
            glacial_blk |= m & (np.abs(lat_blk) > 55.0)

    # ---- DT-07 flags: cold-proxy CLASS disagreements (report only) ---------------
    mnt = (treat == 4) | (treat == 5)
    marine = (treat == 0) | (treat == 1)
    coast = land & ndimage.binary_dilation(marine, S8, 6)
    coastfrac = block_reduce(coast.astype(np.float32))
    fjordfrac = block_reduce((treat == 1).astype(np.float32))
    mntfrac = block_reduce(mnt.astype(np.float32))
    landfrac = block_reduce(land.astype(np.float32))
    landb = landfrac > 0.35
    cold_new = np.abs(lat_blk) > 55.0
    cold_old = old_cold_rows(slug, Hb, Wb, Wn)
    base8 = landb & (coastfrac > 0.012) & ((fjordfrac > 0.003)
                                           | (mntfrac > 0.08))
    authored_f = authored_fjord_mask(slug, Hb, Wb, landb, coastfrac, d,
                                     v1b, corr)
    would_drop = base8 & cold_old & ~cold_new & (d == 8) & ~authored_f
    would_add = base8 & cold_new & ~cold_old & (d != 8)
    cold_flags = dict(
        blocks_cold_status_changed=int((cold_old != cold_new)[landb].sum()),
        auto_fjord_would_drop=int(would_drop.sum()),
        auto_fjord_would_add=int(would_add.sum()),
        note=("CLASS raster left byte-identical to v6 (authored placements "
              "preserved, R32-4); these blocks are flagged on the diff plate "
              "for an author round, not changed."))

    # ---- DT-02 native coverage: every land pixel accounted -----------------------
    covered_blk = d > 0
    cov_up = np.zeros((Hn, Wn), bool)
    cov_up[:Hb * BLOCK, :Wb * BLOCK] = np.kron(
        covered_blk, np.ones((BLOCK, BLOCK), bool))
    uncovered = land & ~cov_up
    lab_u, n_u = ndimage.label(uncovered, S8)
    slices = ndimage.find_objects(lab_u)
    comps = []
    inst_lookup = inst  # block-level
    for ci, sl in enumerate(slices, start=1):
        if sl is None:
            continue
        sy, sx = sl
        y0 = max(sy.start - 1, 0); y1 = min(sy.stop + 1, Hn)
        x0 = max(sx.start - 1, 0); x1 = min(sx.stop + 1, Wn)
        m = lab_u[y0:y1, x0:x1] == ci
        n_px = int(m.sum())
        # half-thickness: max interior EDT (ADQ-12 artifact test)
        half_t = float(ndimage.distance_transform_edt(m).max())
        ring = ndimage.binary_dilation(m, S8, 1) & ~m
        nb_land = ring & land[y0:y1, x0:x1] & cov_up[y0:y1, x0:x1]
        assigned, rule = None, None
        if nb_land.any():
            yy, xx = np.nonzero(nb_land)
            by = np.clip((yy + y0) // BLOCK, 0, Hb - 1)
            bx = np.clip((xx + x0) // BLOCK, 0, Wb - 1)
            ids = inst_lookup[by, bx]
            ids = ids[ids > 0]
            if ids.size:
                assigned = int(np.bincount(ids).argmax())
                rule = "land-adjacent majority instance"
        artifact = half_t <= 3.0 and n_px >= 200 and assigned is None
        comps.append(dict(
            component=ci, n_px=n_px,
            bbox_native=[int(sy.start), int(sx.start),
                         int(sy.stop), int(sx.stop)],
            half_thickness_px=round(half_t, 2),
            assigned_instance=(f"{slug.upper()}-E{assigned:03d}"
                               if assigned else None),
            rule=rule if assigned else
            ("artifact-suspect (ADQ-12 family: half-thickness <= 3 px) - "
             "NOT land; investigate vs source" if artifact
             else "unassigned island - record only, no invented class"),
            artifact_suspect=bool(artifact)))
    unc_px = int(uncovered.sum())
    coverage = dict(
        native_shape=[Hn, Wn], coarse_shape=[Hb, Wb], block_px=BLOCK,
        land_px=int(land.sum()),
        covered_land_px=int((land & cov_up).sum()),
        uncovered_land_px=unc_px,
        uncovered_components=len(comps),
        assigned_px=int(sum(c["n_px"] for c in comps
                            if c["assigned_instance"])),
        island_px=int(sum(c["n_px"] for c in comps
                          if not c["assigned_instance"]
                          and not c["artifact_suspect"])),
        artifact_suspect_px=int(sum(c["n_px"] for c in comps
                                    if c["artifact_suspect"])),
        policy=("every land_final px: covered block -> its instance; uncovered "
                "component -> land-adjacent majority instance (1-px ring, "
                "never across water); else island record; artifact-suspects "
                "excluded from land identity pending source check"))
    # cross-check vs the adopted audit (same inputs => must reconcile)
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    arow = next(s for s in audit["sheets"] if s["sheet"] == slug)
    expect = arow["unclassified_land_pixels"] + arow["cropped_land_pixels"]
    coverage["audit_reconciliation"] = dict(
        audit_unclassified_plus_cropped=expect, v7_uncovered=unc_px,
        match=bool(expect == unc_px))
    recovered_expect = arow["missing_instance_blocks"]
    dt02_check = dict(audit_missing_blocks=recovered_expect,
                      v7_recovered_blocks=recovered_blocks,
                      match=bool(recovered_expect == recovered_blocks))

    # ---- adjacency pairs (toward DT-01; joinable to the worklist) -----------------
    pairs = set()
    for (aA, bB) in ((inst[:-1], inst[1:]), (inst[:, :-1], inst[:, 1:])):
        mm = (aA > 0) & (bB > 0) & (aA != bB)
        for u, v in zip(aA[mm].ravel().tolist(), bB[mm].ravel().tolist()):
            pairs.add((min(u, v), max(u, v)))
    rec_by_nid = {int(r["district_instance_id"].split("E")[-1]): r
                  for r in recs}
    pair_rows = [dict(a=rec_by_nid[u]["district_instance_id"],
                      b=rec_by_nid[v]["district_instance_id"],
                      class_a=rec_by_nid[u]["class_id"],
                      class_b=rec_by_nid[v]["class_id"],
                      a_v6=rec_by_nid[u]["v6_display_id"],
                      b_v6=rec_by_nid[v]["v6_display_id"],
                      status="contract_missing")
                 for u, v in sorted(pairs)]

    # ---- invariants -----------------------------------------------------------------
    inv = {}
    inv["I1_every_classified_block_instanced"] = bool(
        not ((d > 0) & (inst == 0)).any())
    ok = True
    for r in recs:
        m = inst == int(r["district_instance_id"].split("E")[-1])
        _, np_ = ndimage.label(m, S8)
        if np_ != 1:
            ok = False
    inv["I2_all_instances_connected"] = ok
    inv["I3_class_uniform_per_instance"] = all(
        len(np.unique(d[inst == int(r["district_instance_id"]
                                    .split("E")[-1])])) == 1 for r in recs)
    inv["I4_class_raster_identical_to_v6"] = bool((d == v6z["district"]).all())
    inv["I5_coverage_reconciles_audit"] = coverage[
        "audit_reconciliation"]["match"]
    inv["I6_recovered_blocks_match_audit"] = dt02_check["match"]
    inv["I7_author_glacial_preserved"] = all(r["glacial"] for r in authored)
    inv["I8_all_inputs_hashed"] = all("sha256" in v for v in
                                      provenance.values())
    if not all(inv.values()):
        raise SystemExit(f"INVARIANT FAILURE {slug}: {inv}")

    # ---- persist ---------------------------------------------------------------------
    report = dict(
        producer=Path(__file__).name, slug=slug, date=str(date.today()),
        authority=("R32 (DT audit adopted): mapping repairs DT-02/06/07/08/09 "
                   "on the v6 author-reviewed candidate; class raster "
                   "byte-identical to v6"),
        provenance=provenance, block_px=BLOCK,
        n_instances=len(recs),
        n_multipart_groups=len({r["multipart_group"] for r in recs
                                if r["multipart_group"]}),
        n_recovered=sum(1 for r in recs if r["recovered_dt02"]),
        class_counts={D_OF[c]: int((d == c).sum())
                      for c in range(1, 17) if (d == c).any()},
        glacial=glacial_report, cold_proxy_flags=cold_flags,
        dt02_blocks=dt02_check, coverage=coverage,
        adjacency_pairs=pair_rows, invariants=inv, instances=recs)
    np.savez_compressed(
        OUT / f"{slug}_districts.npz", district=d, instance=inst,
        glacial=glacial_blk, lat_blk=lat_blk.astype(np.float32),
        area_blk_km2=area_blk.astype(np.float32),
        cold_flag_drop=would_drop, cold_flag_add=would_add,
        _meta=np.array(json.dumps(dict(
            producer=Path(__file__).name, slug=slug, generation="v7",
            authority="R32 DT mapping repairs on v6",
            class_raster="byte-identical to districts_20260920_v6"))))
    np.savez_compressed(OUT / f"{slug}_coverage.npz",
                        uncovered=np.packbits(uncovered, axis=None),
                        shape=np.array([Hn, Wn]))
    (OUT / f"{slug}_districts.json").write_text(
        json.dumps(report, indent=1), encoding="utf-8")

    # ---- diff plate --------------------------------------------------------------------
    up = 12
    img = np.zeros((Hb * up, Wb * up, 3), np.uint8)
    for c, (_, col) in CLASSES.items():
        img[np.kron(d == c, np.ones((up, up), bool))] = col
    instu = np.kron(inst, np.ones((up, up), np.int32))
    eu = np.zeros(instu.shape, bool)
    eu[:-1] |= instu[:-1] != instu[1:]
    eu[:, :-1] |= instu[:, :-1] != instu[:, 1:]
    img[eu & (instu > 0)] = (30, 30, 30)
    for m_, col in ((np.kron(would_drop, np.ones((up, up), bool)),
                     (255, 0, 255)),
                    (np.kron(would_add, np.ones((up, up), bool)),
                     (255, 120, 0))):
        edge = m_ & ~ndimage.binary_erosion(m_)
        img[edge] = col
    rec_mask = np.zeros((Hb, Wb), bool)
    for r in recs:
        if r["recovered_dt02"]:
            rec_mask |= inst == int(r["district_instance_id"].split("E")[-1])
    ru = np.kron(rec_mask, np.ones((up, up), bool))
    img[ru & ~ndimage.binary_erosion(ru, iterations=2)] = (255, 40, 40)
    gu = np.kron(glacial_blk, np.ones((up, up), bool))
    gd = gu & ((np.add.outer(np.arange(Hb * up), np.arange(Wb * up)) % 8) == 0)
    img[gd] = (240, 250, 255)
    LEG_W = 470
    canvas = Image.new("RGB", (Wb * up + LEG_W, max(Hb * up, 760)),
                       (248, 246, 240))
    canvas.paste(Image.fromarray(img), (0, 0))
    dr = ImageDraw.Draw(canvas)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
    sc = up / BLOCK
    for c_ in comps:
        y0_, x0_, y1_, x1_ = c_["bbox_native"]
        col = ((150, 150, 150) if c_["artifact_suspect"] else
               (250, 210, 0) if c_["assigned_instance"] else (220, 0, 0))
        dr.rectangle([x0_ * sc - 1, y0_ * sc - 1, x1_ * sc + 1, y1_ * sc + 1],
                     outline=col, width=1)
    lx = Wb * up + 14
    dr.text((lx, 8), f"{slug.upper()} districts v7 - DT repair diff (R32)",
            font=f18, fill=(0, 0, 0))
    lines = [
        "CLASSES ARE UNCHANGED from v6 (byte-identical).",
        f"{len(recs)} instances (v6: {arow['instances']}); "
        f"{report['n_recovered']} recovered components (DT-02, red outline);",
        f"{report['n_multipart_groups']} former multipart instances split "
        "(DT-06; thin dark edges).",
        f"Coverage: {unc_px:,} uncovered land px in {len(comps)} components -",
        f"  {coverage['assigned_px']:,} px land-adjacent assigned (yellow box),",
        f"  {coverage['island_px']:,} px island records (red box),",
        f"  {coverage['artifact_suspect_px']:,} px artifact-suspect (gray box).",
        "Glacial overlay recomputed on TRUE cold area (DT-07): diagonal",
        f"  hatch; share {glacial_report['share']}; author designations kept.",
        f"Cold-proxy CLASS flags (review only, NOT applied): magenta = auto",
        f"  fjord would drop ({cold_flags['auto_fjord_would_drop']} blk), "
        f"orange = would add ({cold_flags['auto_fjord_would_add']} blk).",
        "Kethara arc notes -> 'pending L2 footprint' (DT-08)."
        if slug == "kethara" else "",
        "Contract fields: explicit PENDING (DT-01 phase 3).",
    ]
    ly = 40
    for t in lines:
        if t:
            dr.text((lx, ly), t, font=f14, fill=(20, 20, 20))
            ly += 19
    ly += 10
    for c, (name, col) in CLASSES.items():
        dr.rectangle([lx, ly, lx + 18, ly + 14], fill=col, outline=0)
        dr.text((lx + 26, ly - 1), name, font=f14, fill=(0, 0, 0))
        ly += 21
    canvas.save(OUT / f"{slug}_districts_v7_diff_plate.png")
    canvas.save(PUB / f"{slug}_districts_v7_diff_plate.png")
    print(f"DISTRICTS_V7_OK {slug}: {len(recs)} inst "
          f"(+{report['n_recovered']} recovered), coverage match="
          f"{coverage['audit_reconciliation']['match']}, "
          f"glacial share={glacial_report['share']}, "
          f"cold flags drop/add={cold_flags['auto_fjord_would_drop']}/"
          f"{cold_flags['auto_fjord_would_add']}, invariants all green")


if __name__ == "__main__":
    main()
