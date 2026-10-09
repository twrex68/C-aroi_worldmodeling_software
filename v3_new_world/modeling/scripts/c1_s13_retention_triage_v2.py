#!/usr/bin/env python3
"""
c1_s13_retention_triage_v2.py (the integrator, 2026-10-03; v1 + the b1 stitch manifest names, every v17 partition, the R3/R5 source extraction set, heights v14/v15 and the small authored files as KEEP; the superseded 20261001_c1 collapse runs of the c2 sheets as MOVE) -- v1: the author's request "document what is necessary ... and mark
the rest for removal. we need to free disk space").

READ-ONLY. Classifies every entry of intermediates/rf1 (and the two archive roots) into retention classes and writes
registry/RETENTION_TRIAGE_<date>_v1.csv + .json. It deletes and moves NOTHING.

Classes:
  KEEP     -- needed on the working disk: the F80/F81 candidate closures (every generation their PROVENANCE chains
              name, recursively), the b1 stitch set, the current climate / detail freezes' closures, the authored and
              reference inputs, the medium-update inputs (fjord districts, m1/m2 reports), partitions in use.
  RECORD   -- a record the handoffs cite (the m1 / m2 pilot arrays, superseded-but-named candidates): keep, but it may be
              MOVED to the cold archive on F: with its hash manifest.
  MOVE     -- superseded generations not in any current closure: move to the cold archive (F:), nothing deleted.
  DUP      -- exact duplicates (same file set, same sizes): one copy may be deleted after a sha256 confirmation.
  ASK      -- legacy / unclear: the author decides (e.g. rf1/b1, the 2026-09-17 legacy build and its _pre-rerun copies).
"""
import csv
import json
import os
import re
import sys
import time
from pathlib import Path

MOD = Path(__file__).resolve().parents[1]
RF = MOD / "intermediates" / "rf1"
ARCH = MOD / "intermediates" / "archive_s12_20260925"
REG = MOD / "registry"

CANDIDATES = {  # audit F80 / F81 (the Codex audit's baseline_candidates.json agrees)
    "ela_tarem": "20261001_c2", "lp": "20261001_c2", "arisca_ulthwain": "20261001_c2", "alturasia": "20261001_c2",
    "kal_torith": "20261001_c2", "karas_guran": "20261001_r2", "kethara": "20261001_r2", "kal_ushar": "20261001_c1",
    "maris": "20261001_c1", "sironia": "20260929_r1", "polnaria": "20260929_v1", "farhold_group": "20261001_v2"}
STITCH_B1 = ["world_master_20261001_b1_v1", "world_stitch_20261001_b1_v2", "world_raster_2km_20261001_b1_v1",
             "world_master_replay_20261001_b1_v1", "world_raster_2km_replay_20261001_b1_v1", "world_stitch_manifest_20261001_b1",
             "connectivity_ledger_20261001_b1_v2", "stitch_rechecks_20261001_b1_v2", "plates_stitch_20261001_b1_v2",
             "stitch_independence_20261001_b1_v1.json", "stitch_stability_20261001_b1_v1.json"]
FREEZES = ["climate_stage_freeze_20260922_v16.json", "detail_stage_freeze_20260921_v7.json"]
AUTHORED_PREFIXES = ("cont_elev_", "land_area_canon", "lone_tier_thresholds", "authored_lone_classes", "lp_fjord_circles", "lp_fjord_override", "lp_manual_passes", "alturasia_manual_passes", "heights_v14_", "heights_v15_", "basin_inventory_", "sea_cliff_check_20261001_v1", "a3_registration_check", "fjord_districts_", "etopo2022_windows_", "dem_anchors_", "authored_drainage", "island_gazetteer", "island_inventory_",
                     "island_areas_", "rough_region_bindings_", "rough_country_bindings_", "range_types_ruled_", "l2_marine_registry",
                     "physics_mask_", "polnaria_", "world_island_", "alturasia_low_basin_", "glacial_overlay_", "c1_alignment_baseline",
                     "district_targets_", "districts_", "farhold_", "ranges_", "promotion", "hill_art", "fjord_zone_", "range_promotion")
MEDIUM_TAGS = ("20261003_m1", "20261003_m2")


def gen_size(p: Path):
    tot = n = 0
    if p.is_dir():
        for dp, dn, fn in os.walk(p):
            for f in fn:
                try:
                    tot += os.stat(os.path.join(dp, f)).st_size; n += 1
                except OSError:
                    pass
    else:
        tot = p.stat().st_size; n = 1
    return tot, n


def prov_inputs(gen: str):
    """rf1 generation names a generation's PROVENANCE.json (or <file>.provenance.json) names as inputs / parameters."""
    p = RF / gen
    cands = [p / "PROVENANCE.json", RF / (gen + ".provenance.json")]
    for c in cands:
        if c.exists():
            try:
                s = c.read_text(encoding="utf-8", errors="replace")
            except OSError:
                return set()
            names = set(re.findall(r"rf1[\\/]+([A-Za-z0-9][A-Za-z0-9_.\-]*)", s))
            names |= set(re.findall(r"intermediates[\\/]+rf1[\\/]+([A-Za-z0-9][A-Za-z0-9_.\-]*)", s))
            return {n for n in names if (RF / n).exists() and n != gen}
    return set()


def closure(roots):
    seen = set(); stack = list(roots)
    while stack:
        g = stack.pop()
        if g in seen or not (RF / g).exists():
            continue
        seen.add(g)
        stack.extend(prov_inputs(g) - seen)
    return seen


def freeze_gens(fname):
    p = RF / fname
    if not p.exists():
        return set()
    s = p.read_text(encoding="utf-8", errors="replace")
    return {n for n in set(re.findall(r"rf1[\\/]+([A-Za-z0-9][A-Za-z0-9_.\-]*)", s)) if (RF / n).exists()}


def main():
    t0 = time.time()
    entries = sorted(os.listdir(RF))
    cand_roots = [f"drainage_integrity_{tag}_{slug}" for slug, tag in CANDIDATES.items()]
    # every generation of a candidate's (tag, slug) pair is part of its chain (plates, QA, checks, spike, collapse ...)
    chain_same_tag = {e for e in entries for slug, tag in CANDIDATES.items() if e.endswith(f"_{tag}_{slug}")}
    cand_closure = closure(cand_roots + sorted(chain_same_tag))
    stitch_closure = closure([s for s in STITCH_B1 if (RF / s).exists()])
    man = RF / "world_master_20261001_b1_v1" / "stitch_input_manifest.json"
    if man.exists():
        s_ = man.read_text(encoding="utf-8", errors="replace")
        stitch_closure |= closure(sorted({n for n in set(re.findall(r"rf1[\\/]+([A-Za-z0-9][A-Za-z0-9_.\-]*)", s_)) if (RF / n).exists()}))
    freeze_closure = set()
    for f in FREEZES:
        freeze_closure |= closure(sorted(freeze_gens(f)))
    medium_set = {e for e in entries if any(t in e for t in MEDIUM_TAGS)}
    medium_closure = closure(sorted(medium_set))  # their inputs are mostly the candidate chains already kept

    rows = []
    totals = {}
    for e in entries:
        p = RF / e
        b, n = gen_size(p)
        why = ""
        if e in cand_closure or e in chain_same_tag:
            cls = "KEEP"; why = "F80/F81 candidate chain or its provenance closure"
        elif e in stitch_closure:
            cls = "KEEP"; why = "base stitch b1 set (F86/F94/F97) or its closure"
        elif e in freeze_closure or e in FREEZES:
            cls = "KEEP"; why = "current climate/detail freeze closure (R72/R73; L4-L8 production)"
        elif e.startswith(AUTHORED_PREFIXES):
            cls = "KEEP"; why = "authored / reference / registry input"
        elif e.startswith("partition_") and "v17" in e:
            cls = "KEEP"; why = "partition v17 family in use (R86/R87/R89; the stitch manifest names v17b/d/e)"
        elif re.search(r"_rf1_(hills|masks|passes|stats)\.(npz|json)$|_rf1_(hills|masks|passes)\.npz\.integrity\.json$", e):
            cls = "KEEP"; why = "the R3/R5 source extraction set (the author's maps as masks)"
        elif e.endswith(("_c1_ela_tarem", "_c1_lp", "_c1_arisca_ulthwain", "_c1_alturasia")) and "20261001" in e:
            cls = "MOVE"; why = "the 20261001_c1 collapse run of a sheet whose candidate is c2 (F72/F80): superseded"
        elif e in medium_set:
            cls = "RECORD"; why = "medium pilot m1/m2 (F123/F124): a record, not a candidate; arrays may move to F:"
        elif e in medium_closure:
            cls = "KEEP"; why = "input of the medium pilot (fjord regions / field m1)"
        elif e == "b1":
            cls = "ASK"; why = "legacy 2026-09-17 build (pre-R3; 40.7 GB incl. 21 GB _pre-rerun): the author decides"
        elif e.startswith("_ckpt_"):
            cls = "MOVE"; why = "solver checkpoints of a superseded climate run"
        elif e.startswith(("heights_r7_", "heights_v12_", "heights_v13_", "heights_v16_", "carve_windows_", "lake_lobe_", "detail_", "erosion_lp_pilot", "lem_sweep_")):
            cls = "MOVE"; why = "superseded S7-S12 record (kept in the cold archive)"
        else:
            m = re.search(r"_(2026\d{4})", e)
            d = m.group(1) if m else ""
            if d and d <= "20260930":
                cls = "MOVE"; why = f"dated {d}, not in any current closure: superseded"
            else:
                cls = "ASK"; why = "undated or recent and not in a closure: check before moving"
        rows.append(dict(entry=e, klass=cls, bytes=b, gb=round(b / 1e9, 3), files=n, why=why))
        totals.setdefault(cls, [0, 0]); totals[cls][0] += b; totals[cls][1] += 1

    # the two archive roots (sizes only; the per-entry classes are in the triage document)
    arch_rows = []
    if ARCH.exists():
        for e in sorted(os.listdir(ARCH)):
            b, n = gen_size(ARCH / e)
            arch_rows.append(dict(entry=f"archive_s12_20260925/{e}", bytes=b, gb=round(b / 1e9, 3), files=n))
        sess = ARCH / "session_4a6a0a52_20261001_03"
        if sess.exists():
            for e in sorted(os.listdir(sess)):
                b, n = gen_size(sess / e)
                arch_rows.append(dict(entry=f"archive_s12_20260925/session_4a6a0a52_20261001_03/{e}", bytes=b, gb=round(b / 1e9, 3), files=n))

    REG.mkdir(exist_ok=True)
    stamp = time.strftime("%Y%m%d")
    out_csv = REG / f"RETENTION_TRIAGE_{stamp}_v1.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["entry", "klass", "bytes", "gb", "files", "why"]); w.writeheader(); w.writerows(rows)
    out_arch = REG / f"RETENTION_TRIAGE_{stamp}_archive_sizes_v1.csv"
    with open(out_arch, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["entry", "bytes", "gb", "files"]); w.writeheader(); w.writerows(arch_rows)
    summ = dict(written=time.strftime("%Y-%m-%d %H:%M"), rf1_entries=len(rows), totals_gb={k: [round(v[0] / 1e9, 1), v[1]] for k, v in totals.items()},
                candidate_closure=sorted(cand_closure | chain_same_tag), stitch_closure=sorted(stitch_closure), freeze_closure=sorted(freeze_closure),
                csv=str(out_csv), archive_csv=str(out_arch), seconds=round(time.time() - t0))
    (REG / f"RETENTION_TRIAGE_{stamp}_v1.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in summ.items() if not k.endswith("closure")}, indent=1))
    print("candidate closure:", len(cand_closure | chain_same_tag), "stitch:", len(stitch_closure), "freeze:", len(freeze_closure))


if __name__ == "__main__":
    main()
