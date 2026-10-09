"""c1_island_inventory_fix_v1.py -- the island inventory v3: v2 with ONLY the R108-4 rows re-measured (2026-10-01).

Why. c1_island_inventory_v2 measured each body's area with the row's cell area at the sheet's centre column (audit F70 /
D35); on the rotated sheets a row crosses latitudes. The per-cell areas (c1_island_areas_v2 ->
rf1/island_areas_20261001_v2/island_areas.json) put exactly three bodies in another size bin of the island plateau contract
(R100-3): KARAS_GURAN-ISL-017 (karas_guran body 68) large -> medium, KETHARA-ISL-040 (kethara body 37) medium -> small,
KAL_TORITH-ISL-019 (kal_torith body 56) islet -> small and so ELIGIBLE. The author (R108-4): "rebuild, Islands should be
cheap in time/comput" -- the three are corrected and every other island's treatment is frozen.

What it does. It loads the v2 inventory and, for each --fix body (sheet:body; default the three), takes the area from
island_areas.json (the same body: sheet, body and px checked) and re-applies v2's OWN per-row rules (the code below
mirrors c1_island_inventory_v2.py lines 90-95, 192-204, 236-238, 259-268):
  area_km2 = round(A, 1); size_bin by BINS; eligible = A >= 100 and px >= 12 and no authored exception; status by eligibility;
  plateau_class_m = PLATEAU_CLASS[bin] (a row entering large / massive is REFUSED: the high-class rank is global);
  plateau_top_proposed_m = round(class x (0.85 + 0.15 draw3)) capped at 0.6 x the stamp top;
  a NEWLY eligible row takes its seeded draws (SS.rng(SEED, "island_inventory_v1", *seed_key), as v2), a feature_category
  (below), plateau_cover_target and plateau_blocks by v2's formulas; a row leaving eligibility is REFUSED (not needed).
Everything else is frozen: every other row is byte-identical to v2 (checked here row by row), the three rows keep their
draws, feature_category (a row that was eligible), cover target and blocks, and their key order. Each corrected row gains
one key, "correction_r108", with the v2 values of every changed field and the source.

The newly eligible row's feature_category (v2's allocation is GLOBAL over the eligible rows, stratified by size bin, the
seeded order inside the bin; re-running it would move other islands, so it is not re-run): the category that keeps the
row's SHEET count shares closest to 10/40/50 (L1 over the three shares); a tie is broken by v2's own seeded rule -- the
zone of the bin's frozen order (busy / medium / low, by draw + 0.25 log10(area)/6) the row's score falls in; then by the
global L1 count distance to largest_remainder(N, 10/40/50). --category sheet:body=cat overrides. The evaluation of all
three categories is written to the report.

The totals, per_sheet and allocation blocks are recomputed from the rows with v2's definitions (allocation.targets for
the new N; per_bin and shares the pre-override realized counts, as v2 wrote them; shares_after_overrides; the large +
massive plateau classes). The v2 values sit beside them under "corrections_r108". The rest of the file is v2's.

    python c1_island_inventory_fix_v1.py --inventory <v2 inventory.json> --areas <island_areas.json> --out <dir>
           [--fix karas_guran:68 kethara:37 kal_torith:56] [--category kal_torith:56=low]

Outputs: <out>/inventory.json (v2's format: json indent 1, ensure_ascii False, CRLF as v2's Path.write_text on Windows),
<out>/report.json (the diff, the category evaluation, the checks). Refuses an existing --out.
"""
from __future__ import annotations

import argparse
import copy
import json
from datetime import date
from pathlib import Path

import numpy as np

import cearoi_seeds_v1 as SS

# ---- v2's constants (c1_island_inventory_v2.py lines 45, 69-75), copied; checked against the v2 file's conventions block
SEED = 20260918
BINS = [("islet", 0.0), ("small", 100.0), ("medium", 2000.0), ("large", 20000.0), ("massive", 200000.0)]
MIN_PX = 12
BUSY_W = {"massive": 0.30, "large": 0.20, "medium": 0.10, "small": 0.05}
MEDIUM_W = 0.40
PLATEAU_CLASS = {"massive": 2000.0, "large": 2000.0, "medium": 1200.0, "small": 500.0, "islet": None}
HIGH_CLASS_SHARE = (("3000", 0.10, 3000.0), ("2500", 0.15, 2500.0))
TARGET = {"busy": 0.10, "medium": 0.40, "low": 0.50}
DEFAULT_FIX = ["karas_guran:68", "kethara:37", "kal_torith:56"]
ROW_ORDER_ELIG = ["draw", "draw2", "draw3", "feature_category", "plateau_class_m", "plateau_top_proposed_m", "note_stamps",
                  "plateau_cover_target", "plateau_blocks"]


def size_bin(km2):
    b = BINS[0][0]
    for name, lo in BINS:
        if km2 >= lo:
            b = name
    return b


def largest_remainder(total, weights):          # c1_island_inventory_v2.py:103-109
    w = np.asarray(weights, np.float64); w = w / max(w.sum(), 1e-12) * total
    fl = np.floor(w).astype(int); rem = total - int(fl.sum())
    order = np.argsort(-(w - fl))
    for i in order[:rem]:
        fl[i] += 1
    return fl


def category_shares(elig, bins):                 # c1_island_inventory_v2.py:112-118
    N = len(elig)
    tot_area = sum(r["area_km2"] for r in elig)
    return {c: dict(count=sum(1 for r in elig if r["feature_category"] == c), count_share=round(sum(1 for r in elig if r["feature_category"] == c) / max(N, 1), 3),
                    area_share=round(sum(r["area_km2"] for r in elig if r["feature_category"] == c) / max(tot_area, 1), 3),
                    by_bin={b: sum(1 for r in elig if r["feature_category"] == c and r["size_bin"] == b) for b in bins}) for c in ("busy", "medium", "low")}


def bin_score(r):                                # c1_island_inventory_v2.py:249 (the seeded order inside a bin)
    return r["draw"] + 0.25 * np.log10(max(r["area_km2"], 1.0)) / 6.0


def dumps(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", required=True, help="the v2 inventory.json (rf1/island_inventory_20260926_v2)")
    ap.add_argument("--areas", required=True, help="island_areas.json (rf1/island_areas_20261001_v2)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--fix", nargs="*", default=DEFAULT_FIX, help="sheet:body rows to re-measure (default the R108-4 three)")
    ap.add_argument("--category", nargs="*", default=[], help="sheet:body=busy|medium|low for a newly eligible row (default: the rule)")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    raw = Path(a.inventory).read_bytes()
    inv = json.loads(raw.decode("utf-8"))
    crlf = b"\r\n" in raw
    rt = dumps(inv)
    rt_b = (rt.replace("\n", "\r\n") if crlf else rt).encode("utf-8")
    if rt_b != raw:
        raise SystemExit("REFUSED: the base inventory does not round-trip byte-for-byte through json (cannot prove the frozen rows)")
    cv = inv["conventions"]
    if [list(b) for b in BINS] != cv["bins_km2"] or MIN_PX != cv["min_px"] or BUSY_W != cv["busy_weights"] or MEDIUM_W != cv["medium_weight"] \
            or {k: v for k, v in PLATEAU_CLASS.items()} != cv["plateau_class_m"] or [list(h) for h in HIGH_CLASS_SHARE] != cv["high_class_share"] or SEED != inv["seed"]:
        raise SystemExit("REFUSED: the base inventory's conventions differ from v2's constants copied here")
    areas = json.loads(Path(a.areas).read_text(encoding="utf-8"))
    area_by = {(r["sheet"], int(r["body"])): r for r in areas["islands"]}
    base = copy.deepcopy(inv)
    rows = inv["islands"]
    pos = {(r["sheet"], r["body"]): i for i, r in enumerate(rows) if r.get("body") is not None}
    cat_force = {}
    for s in a.category:
        k_, _, c_ = s.partition("=")
        sh_, _, b_ = k_.partition(":")
        if c_ not in TARGET:
            raise SystemExit(f"REFUSED: --category {s}")
        cat_force[(sh_, int(b_))] = c_
    # sanity: v2's seeded draws reproduce (the eligible rows)
    n_draw_ok = 0
    for r in rows:
        if r.get("eligible") and r.get("draw") is not None:
            rg = SS.rng(SEED, "island_inventory_v1", *[str(k) for k in r["seed_key"]])
            if (float(rg.random()), float(rg.random()), float(rg.random())) != (r["draw"], r["draw2"], r["draw3"]):
                raise SystemExit(f"REFUSED: the v2 draws do not reproduce for {r['sheet']}:{r['body']}")
            n_draw_ok += 1
    elig_v2 = [r for r in rows if r.get("eligible")]
    fixes = []
    for s in a.fix:
        sh_, _, b_ = s.partition(":")
        key = (sh_, int(b_))
        if key not in pos:
            raise SystemExit(f"REFUSED: no inventory row {s}")
        ar = area_by.get(key)
        if ar is None:
            raise SystemExit(f"REFUSED: no island_areas row {s}")
        r = rows[pos[key]]
        if int(ar["px"]) != int(r["px"]) or (ar.get("px_inventory") is not None and int(ar["px_inventory"]) != int(r["px"])):
            raise SystemExit(f"REFUSED: {s}: px {r['px']} (inventory) vs {ar['px']} (island_areas)")
        fixes.append((key, r, ar))
    # ---- the per-row corrections
    corr = []
    new_elig = []
    for key, r, ar in fixes:
        before = {k: copy.deepcopy(r.get(k)) for k in ("area_km2", "size_bin", "eligible", "status", "plateau_class_m", "plateau_top_proposed_m", "feature_category",
                                                         "plateau_cover_target", "plateau_blocks", "draw", "draw2", "draw3")}
        A = float(ar["area_km2"])
        sb = size_bin(A)
        if sb in ("large", "massive") and r.get("size_bin") not in ("large", "massive"):
            raise SystemExit(f"REFUSED: {key} would enter {sb}: the high-class rank is global (not handled by a per-row fix)")
        ex = r.get("authored_exception")
        el = bool(A >= 100.0 and int(r["px"]) >= MIN_PX and ex is None)
        if r.get("eligible") and not el:
            raise SystemExit(f"REFUSED: {key} would leave eligibility (not handled)")
        r["area_km2"] = round(A, 1)
        r["size_bin"] = sb
        r["eligible"] = el
        if ex is not None:
            r["status"] = "AUTHORED EXCEPTION: keeps its drawn geology (R100-3); listed separately"
        elif not el:
            r["status"] = "UNDER-RESOLVED islet: no plateau; delivery = Stage G shoreline feathering + rolling relief in Stage F"
        elif not before["eligible"]:
            r["status"] = "processed (plateau recipe, R100-3)"
        if el:
            if not before["eligible"]:
                rg = SS.rng(SEED, "island_inventory_v1", *[str(k) for k in r["seed_key"]])
                r["draw"] = float(rg.random()); r["draw2"] = float(rg.random()); r["draw3"] = float(rg.random())
                new_elig.append(key)
            if sb in ("large", "massive"):
                pc = r["plateau_class_m"]               # unchanged (a large <-> massive move keeps its ranked class)
            else:
                pc = PLATEAU_CLASS[sb]
            r["plateau_class_m"] = pc
            top = round(pc * (0.85 + 0.15 * r["draw3"]), 0)
            if r.get("stamp_top_m") is not None and r["stamp_top_m"] > 0:
                top = round(min(top, 0.6 * r["stamp_top_m"]), 0)
                r["note_stamps"] = "drawn mountain stamps stay the summits; the plateau is held under 0.6 x the stamp top (carried from R98, a proposal)"
            r["plateau_top_proposed_m"] = top
        corr.append(dict(key=key, row=r, before=before, area=ar))
    # ---- the newly eligible rows' feature_category (v2 allocation not re-run)
    cat_eval = []
    rows_after_partial = [r for r in rows if r.get("eligible")]
    N_new = len(rows_after_partial)
    lr = largest_remainder(N_new, [TARGET["busy"], TARGET["medium"], TARGET["low"]])
    tgt_new = dict(busy=int(lr[0]), medium=int(lr[1]), low=int(lr[2]))
    for key in new_elig:
        r = rows[pos[key]]
        sheet_el = [x for x in rows_after_partial if x["sheet"] == key[0] and (x["sheet"], x["body"]) != key]
        glob_el = [x for x in rows_after_partial if (x["sheet"], x["body"]) != key and x.get("feature_category") is not None]
        nS = len(sheet_el) + 1
        # the bin's frozen seeded order (pre-override categories, as v2 assigned them)
        pre_cat = {}
        for o in inv.get("overrides_applied", []):
            fc = (o.get("fields_changed") or {}).get("feature_category")
            if fc:
                pre_cat[(o["sheet"], o["body"])] = fc["before"]
        bin_rows = sorted([x for x in glob_el if x["size_bin"] == r["size_bin"]], key=lambda x: (-bin_score(x), x["sheet"], x["body"]))
        sc_ = bin_score(r)
        rank = sum(1 for x in bin_rows if bin_score(x) > sc_)
        cats_sorted = [pre_cat.get((x["sheet"], x["body"]), x["feature_category"]) for x in bin_rows]
        zone = cats_sorted[min(rank, len(cats_sorted) - 1)] if cats_sorted else "low"
        zone_bounds = {c: [i for i, cc in enumerate(cats_sorted) if cc == c] for c in ("busy", "medium", "low")}
        ev = []
        for c in ("busy", "medium", "low"):
            cnt = {k: sum(1 for x in sheet_el if x["feature_category"] == k) + (1 if k == c else 0) for k in TARGET}
            l1 = sum(abs(cnt[k] / nS - TARGET[k]) for k in TARGET)
            l2 = sum((cnt[k] / nS - TARGET[k]) ** 2 for k in TARGET)
            gc = {k: sum(1 for x in glob_el if pre_cat.get((x["sheet"], x["body"]), x["feature_category"]) == k) + (1 if k == c else 0) for k in TARGET}   # pre-override, as v2's targets
            gl1 = sum(abs(gc[k] - tgt_new[k]) for k in TARGET)
            ev.append(dict(category=c, sheet_counts=cnt, sheet_shares={k: round(cnt[k] / nS, 4) for k in TARGET}, sheet_l1=round(l1, 6), sheet_l2=round(l2, 6),
                           sheet_max_dev=round(max(abs(cnt[k] / nS - TARGET[k]) for k in TARGET), 6), in_bin_zone=(c == zone),
                           global_counts=gc, global_l1_vs_targets=gl1))
        best = min(ev, key=lambda e: (round(e["sheet_l1"], 9), 0 if e["in_bin_zone"] else 1, e["global_l1_vs_targets"]))
        chosen = cat_force.get(key, best["category"])
        r["feature_category"] = chosen
        r["plateau_cover_target"] = round(0.30 + 0.30 * ((r["draw"] * 7.31) % 1.0), 2)
        r["plateau_blocks"] = int(1 + ((r["draw2"] * 5.17) % 1.0) * (3 if chosen == "busy" else 2.0)) + (1 if chosen == "busy" else 0)
        cat_eval.append(dict(sheet=key[0], body=key[1], gazetteer_id=r.get("gazetteer_id"), chosen=chosen, forced=key in cat_force,
                             rule="min sheet L1 over the count shares vs 10/40/50; tie -> v2's seeded in-bin zone; then the global L1 vs largest_remainder(N)",
                             sheet_eligible_with_row=nS, in_bin=dict(bin=r["size_bin"], score=round(float(sc_), 6), rank0=rank, of=len(bin_rows),
                                                                    zones={c: ([min(v), max(v)] if v else None) for c, v in zone_bounds.items()}, zone=zone),
                             global_targets_N=tgt_new, evaluation=ev))
    # ---- key order of a newly eligible row = v2's (the eligible fields after "status")
    for c in corr:
        r = c["row"]
        if (c["key"]) in new_elig:
            head = [k for k in r if k not in ROW_ORDER_ELIG]
            r2 = {k: r[k] for k in head}
            for k in ROW_ORDER_ELIG:
                if k in r:
                    r2[k] = r[k]
            rows[pos[c["key"]]] = r2
            c["row"] = r2
    # ---- the correction record on each corrected row (the only added key)
    for c in corr:
        r = c["row"]
        changed = {k: dict(v2=c["before"][k], v3=r.get(k)) for k in c["before"] if c["before"][k] != r.get(k)}
        r["correction_r108"] = dict(authority="R108-4 (ADQ-154); audit F70 / D35", producer="c1_island_inventory_fix_v1.py",
                                    area_source="island_areas_20261001_v2/island_areas.json (per-cell spherical area, c1_island_areas_v2)",
                                    area_km2_measured=c["area"]["area_km2"], changed=changed)
        c["changed"] = changed
    # ---- the derived blocks, recomputed with v2's definitions
    elig = [r for r in rows if r.get("eligible")]
    bins_ = {b: [r for r in elig if r["size_bin"] == b] for b, _ in BINS if b != "islet"}
    N = len(elig)
    pre_cat = {}
    for o in inv.get("overrides_applied", []):
        fc = (o.get("fields_changed") or {}).get("feature_category")
        if fc:
            pre_cat[(o["sheet"], o["body"])] = fc["before"]
    elig_pre = []
    for r in elig:
        rr = dict(r)
        if (r["sheet"], r["body"]) in pre_cat:
            rr["feature_category"] = pre_cat[(r["sheet"], r["body"])]
        elig_pre.append(rr)
    nb_, nm_ = largest_remainder(N, [0.10, 0.40, 0.50])[:2]
    per_bin = {b: dict(n=len(lst), busy=sum(1 for r in elig_pre if r["size_bin"] == b and r["feature_category"] == "busy"),
                       medium=sum(1 for r in elig_pre if r["size_bin"] == b and r["feature_category"] == "medium"),
                       low=sum(1 for r in elig_pre if r["size_bin"] == b and r["feature_category"] == "low")) for b, lst in bins_.items()}
    lm_pre = [r for r in elig_pre if r["size_bin"] in ("large", "massive")]
    pre_class = {}
    for o in inv.get("overrides_applied", []):
        fc = (o.get("fields_changed") or {}).get("plateau_class_m")
        if fc:
            pre_class[(o["sheet"], o["body"])] = fc["before"]
    pclass = {str(int(k)): sum(1 for r in lm_pre if pre_class.get((r["sheet"], r["body"]), r["plateau_class_m"]) == k) for k in (2000.0, 2500.0, 3000.0)}
    # the high-class rank with the corrected rows: does any OTHER large / massive row's rank-assigned class change?
    lm_rank = sorted(lm_pre, key=lambda r: -(r["draw2"] + 0.5 * np.log10(max(r["area_km2"], 1.0)) / 6.0))
    n3 = int(round(HIGH_CLASS_SHARE[0][1] * len(lm_rank))); n25 = int(round(HIGH_CLASS_SHARE[1][1] * len(lm_rank)))
    hc_moved = []
    for j, r in enumerate(lm_rank):
        want = 3000.0 if j < n3 else (2500.0 if j < n3 + n25 else 2000.0)
        have = pre_class.get((r["sheet"], r["body"]), r["plateau_class_m"])
        if want != have:
            hc_moved.append(dict(sheet=r["sheet"], body=r["body"], gazetteer_id=r.get("gazetteer_id"), frozen=have, rank_rule=want))
    # counterfactual: v2's allocation re-run on the corrected eligible set -- how many OTHER rows would move (not applied)
    cf_moves = []
    cf_bins = {b: [r for r in elig_pre if r["size_bin"] == b] for b, _ in BINS if b != "islet"}
    bw = np.array([BUSY_W[b] * len(cf_bins[b]) for b in cf_bins]); mw = np.array([MEDIUM_W * len(cf_bins[b]) for b in cf_bins])
    bpb = largest_remainder(int(nb_), bw); mpb = largest_remainder(int(nm_), mw)
    fixed_keys = {c["key"] for c in corr}
    for (b, lst), nb, nm in zip(cf_bins.items(), bpb, mpb):
        nb = min(int(nb), len(lst)); nm = min(int(nm), len(lst) - nb)
        for j, r in enumerate(sorted(lst, key=lambda r: (-bin_score(r), r["sheet"], r["body"]))):
            want = "busy" if j < nb else ("medium" if j < nb + nm else "low")
            if want != r["feature_category"] and (r["sheet"], r["body"]) not in fixed_keys:
                cf_moves.append(dict(sheet=r["sheet"], body=r["body"], gazetteer_id=r.get("gazetteer_id"), bin=b, frozen=r["feature_category"], rerun=want))
    old = dict(totals=base["totals"], per_sheet={c["key"][0]: base["per_sheet"][c["key"][0]] for c in corr},
               allocation={k: base["allocation"][k] for k in ("targets", "per_bin", "shares", "shares_after_overrides", "large_massive_plateau_classes", "majority_large_2000")})
    inv["totals"] = dict(bodies=len(rows), eligible=N, exceptions=sum(1 for r in rows if r.get("authored_exception")), islets=sum(1 for r in rows if r.get("size_bin") == "islet"),
                         world_only=inv["totals"]["world_only"], by_bin={b: sum(1 for r in rows if r.get("size_bin") == b) for b, _ in BINS})
    for sh in sorted({c["key"][0] for c in corr}):
        srows = [r for r in rows if r["sheet"] == sh]
        ps = inv["per_sheet"][sh]
        ps["island_km2"] = round(float(sum(r["area_km2"] for r in srows)))
        ps["eligible"] = sum(1 for r in srows if r["eligible"])
        ps["exceptions"] = sum(1 for r in srows if r["authored_exception"])
        ps["by_bin"] = {b: sum(1 for r in srows if r["size_bin"] == b) for b, _ in BINS}
    al = inv["allocation"]
    al["targets"] = dict(busy=int(nb_), medium=int(nm_), low=int(N - nb_ - nm_))
    al["per_bin"] = per_bin
    al["shares"] = category_shares(elig_pre, bins_)
    al["shares_after_overrides"] = category_shares(elig, bins_)
    al["large_massive_plateau_classes"] = pclass
    al["majority_large_2000"] = bool(pclass.get("2000", 0) > 0.5 * max(len(lm_pre), 1))
    # ---- the frozen-row proof (every other row byte-identical to v2)
    fixed_idx = {pos[c["key"]] for c in corr}
    if len(rows) != len(base["islands"]):
        raise SystemExit("REFUSED: the row count changed")
    n_same = 0
    for i, (r0, r1) in enumerate(zip(base["islands"], rows)):
        if i in fixed_idx:
            continue
        if dumps(r0) != dumps(r1):
            raise SystemExit(f"REFUSED: row {i} ({r0.get('sheet')}:{r0.get('body')}) changed")
        n_same += 1
    inv["producer"] = Path(__file__).name
    inv["date"] = str(date.today())
    inv["authority"] = inv["authority"] + "; R108-4 (ADQ-154): three rows re-measured (audit F70 / D35), every other row frozen"
    inv["inputs"] = dict(inv["inputs"], base_inventory=str(a.inventory), areas=str(a.areas))
    inv["corrections_r108"] = dict(
        authority="R108-4 (ADQ-154): 'rebuild, Islands should be cheap in time/comput'; audit F70 / D35",
        method="v2 + only the listed rows re-measured with the per-cell area (c1_island_areas_v2); v2's per-row rules re-applied to them; "
               "the v2 allocation and high-class rank NOT re-run (every other row frozen); totals / per_sheet / allocation recomputed from the rows",
        rows=[dict(sheet=c["key"][0], body=c["key"][1], gazetteer_id=c["row"].get("gazetteer_id"), name=c["row"].get("name"), area_km2_measured=c["area"]["area_km2"],
                   changed=c["changed"]) for c in corr],
        new_category=cat_eval, v2_blocks=old, frozen_rows_byte_identical=n_same,
        high_class_rank_moves_if_rerun=hc_moved, allocation_moves_if_rerun=dict(count=len(cf_moves), rows=cf_moves))
    out.mkdir(parents=True)
    txt = dumps(inv)
    (out / "inventory.json").write_bytes((txt.replace("\n", "\r\n") if crlf else txt).encode("utf-8"))
    rep = dict(producer=Path(__file__).name, date=str(date.today()), base=str(a.inventory), areas=str(a.areas), fixed=[f"{c['key'][0]}:{c['key'][1]}" for c in corr],
               rows_total=len(rows), rows_frozen_byte_identical=n_same, v2_draws_reproduced=n_draw_ok, corrections=inv["corrections_r108"]["rows"],
               new_category=cat_eval, totals_v2=base["totals"], totals_v3=inv["totals"], allocation_v3={k: al[k] for k in ("targets", "per_bin", "large_massive_plateau_classes")},
               high_class_rank_moves_if_rerun=hc_moved, allocation_moves_if_rerun=len(cf_moves), seed=SEED, seed_keys=["island_inventory_v1", "<the row's seed_key>"])
    (out / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print("INVENTORY_FIX_OK", out, "fixed", rep["fixed"], "frozen rows", n_same, "eligible", N, flush=True)
    for c in corr:
        print("  ", c["key"], {k: (v["v2"], v["v3"]) for k, v in c["changed"].items() if k not in ("status",)}, flush=True)
    for e in cat_eval:
        print("   category", e["sheet"], e["body"], "->", e["chosen"], [(x["category"], x["sheet_l1"], x["in_bin_zone"], x["global_l1_vs_targets"]) for x in e["evaluation"]], flush=True)
    print("   rerun would move", len(cf_moves), "other rows' categories and", len(hc_moved), "high classes (not applied)", flush=True)


if __name__ == "__main__":
    main()
