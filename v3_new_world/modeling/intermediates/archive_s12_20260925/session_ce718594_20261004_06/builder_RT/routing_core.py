"""routing_core.py -- builds the per-land routing graph from directives_data, validates indices
against candidates_by_continent.json, finds unaddressed basins, resolves the ambiguous
double-mention basins by geometry, and binds terminal directives (shore/bay/inlet/fjords/carrand/
sea/lake) to an actual coastline/lake/fjord point by direction-word ray-casting against the
sheet's real land/sea, lake_id and fjord-district rasters.

Writes routing_core_<slug>.json per sheet and a combined routing_core_report.json. Obfuscated
placeholder nodes (OBF:...) are left UNRESOLVED here; obfuscation.py resolves them from the
plates' actual label geometry in a second pass, and finalize_graph.py merges everything.
"""
import json
import time

import numpy as np

import directives_data as DD
import geom_ops as G
import rt_lib as RT

MAX_DIST_FRAC = 0.9  # ray-cast search radius as a fraction of the sheet's larger dimension


def plain(label):
    return "C" + label[1:]


def convert_node(n):
    if isinstance(n, dict):
        return dict(n)
    if isinstance(n, str) and n.startswith("OBF:"):
        return n
    return plain(n)


def basins_total_to_valid_set(n):
    return {f"C{i}" for i in range(1, n + 1)}


def build_land_graph(land):
    """Converts one land's directives_data entry to plain-index edges + diagnostics."""
    edges = []
    bad_refs = []
    for e in land["edges"]:
        frm = convert_node(e["frm"])
        to = convert_node(e["to"])
        for node, role in ((frm, "frm"), (to, "to")):
            if isinstance(node, str) and not node.startswith("OBF:"):
                if node not in basins_total_to_valid_set(land["basins_total"]):
                    bad_refs.append(dict(role=role, index=node, text=e["text"]))
        edges.append(dict(frm=frm, to=to, text=e["text"], implicit=e.get("implicit", False),
                           note=e.get("note")))
    endorheic = []
    for en in land["endorheic"]:
        idx = plain(en["index"])
        endorheic.append(dict(index=idx, quality=en["quality"], text=en["text"]))
    return edges, endorheic, bad_refs


def mentioned_set(edges, endorheic):
    s = set()
    for e in edges:
        for node in (e["frm"], e["to"]):
            if isinstance(node, str) and not node.startswith("OBF:"):
                s.add(node)
    for en in endorheic:
        s.add(en["index"])
    return s


def out_edges_by_source(edges):
    d = {}
    for e in edges:
        frm = e["frm"]
        if isinstance(frm, str):
            d.setdefault(frm, []).append(e)
    return d


def resolve_chains(edges, endorheic, valid_set):
    """For every mentioned basin index, follow its outgoing edge(s) to a terminal. Returns
    dict(index -> resolution). A resolution is one of:
      {"status": "endorheic", "quality":...}
      {"status": "chain", "hops": [idx,...], "terminal": {...}}       (single, unambiguous)
      {"status": "pending_obf", "hops": [...], "obf": "OBF:..."}      (stops at an unresolved OBF)
      {"status": "ambiguous", "hops": [idx], "branches": [ {terminal|obf,...}, ... ]}  (idx itself
          has >1 outgoing edge -- the true conflict basin; geometry is resolved HERE ONLY)
      {"status": "continues_to_ambiguous", "hops":[...], "basin": <idx of the true conflict basin>}
          (idx's own chain is unambiguous but passes through a downstream basin that IS ambiguous;
          no separate geometry resolution -- see that basin's own "ambiguous" record)
      {"status": "no_outgoing_edge"}
      {"status": "cycle", "hops": [...]}
    """
    endo_quality = {en["index"]: en["quality"] for en in endorheic}
    outs = out_edges_by_source(edges)
    ambiguous_basins = {idx for idx, lst in outs.items() if len(lst) > 1}

    def follow(idx, visited):
        if idx in visited:
            return {"status": "cycle", "hops": visited + [idx]}
        visited = visited + [idx]
        if idx in ambiguous_basins:
            return {"status": "continues_to_ambiguous", "hops": visited, "basin": idx}
        my_outs = outs.get(idx, [])
        if not my_outs:
            if idx in endo_quality:
                return {"status": "endorheic", "quality": endo_quality[idx], "hops": visited}
            return {"status": "no_outgoing_edge", "hops": visited}
        return _follow_one(my_outs[0], visited)

    def _follow_one(e, visited):
        to = e["to"]
        if isinstance(to, dict):
            return {"status": "chain", "hops": visited, "terminal": to, "via_text": e["text"]}
        if isinstance(to, str) and to.startswith("OBF:"):
            return {"status": "pending_obf", "hops": visited, "obf": to, "via_text": e["text"]}
        return follow(to, visited)

    # iterate in a fixed numeric order -- valid_set/ambiguous_basins are python sets, whose
    # iteration order depends on string hash randomization (PYTHONHASHSEED), which would
    # otherwise make the JSON dict key order (though never its content) vary run to run
    result = {}
    for idx in sorted(valid_set, key=lambda s: int(s[1:])):
        if idx in mentioned_set(edges, endorheic) or idx in outs:
            result[idx] = follow(idx, [])

    # now resolve each TRUE ambiguous basin exactly once, in its own entry
    for ab in sorted(ambiguous_basins, key=lambda s: int(s[1:])):
        branches = [_follow_one(e, [ab]) for e in outs[ab]]
        result[ab] = {"status": "ambiguous", "hops": [ab], "branches": branches}
    return result


# ------------------------------------------------------------------------------------------------
def load_sheet_rasters(slug, log):
    with RT.Timer(f"{slug} load rasters", log):
        cid = np.load(RT.continent_ids_path(slug))
        land = cid > 0
        p = RT.partition_npz_path(slug)
        lake_id = None
        if p is not None and p.exists():
            z = np.load(p)
            lake_id = z["lake_id"]
        fjp = RT.RF / "fjord_districts_20261002_v1" / "fjord_districts.npz"
        fjord_mask = None
        if fjp.exists():
            zf = np.load(fjp)
            if slug in zf.files:
                fjord_mask = zf[slug] > 0
        basin_rows = RT.load_basin_csv(slug)
    return dict(cid=cid, land=land, lake_id=lake_id, fjord_mask=fjord_mask, basin_rows=basin_rows,
                shape=cid.shape)


def sea_mask_of(rasters):
    return ~rasters["land"]


def ray_or_none(mask, sy, sx, angle, max_dist):
    if mask is None or angle is None:
        return None
    return G.cast_cone(mask, sy, sx, angle, max_dist)


def resolve_ambiguous_by_geometry(land_name, idx, branches, lookup, rasters, max_dist, log):
    """Geometric evidence for a basin whose text gives it two conflicting direct terminals
    (R127-2 item 2's C17, plus the two further instances this builder found). Uses: (1) a ray-cast
    from the sink toward each candidate's compass bearing against the sea mask (does that
    direction actually reach open water within the sheet?), and (2) where the basin already has
    an existing (pre-R127) computed natural spill_target == 'sea', the bearing from sink to that
    spill point as a direct physical signal. Returns evidence dict; the PICK is [PROPOSED]."""
    b = lookup[idx]
    sy, sx = b["sink_y"], b["sink_x"]
    row = rasters["basin_rows"].get(b["basin_id"])
    evidence = {"index": idx, "land": land_name, "basin_id": b["basin_id"], "sink_y": sy, "sink_x": sx,
                "lat": b["lat"], "lon": b["lon"], "existing_spill_target": row["spill_target"] if row else None,
                "existing_spill_chain": row["spill_chain"] if row else None, "candidates": []}
    if row is not None:
        try:
            spy, spx = float(row["spill_y"]), float(row["spill_x"])
            evidence["existing_spill_bearing_deg"] = round(G.bearing_between(sy, sx, spy, spx), 1)
            evidence["existing_spill_compass"] = G.angle_to_compass8(evidence["existing_spill_bearing_deg"])
        except Exception:
            pass
    sea = sea_mask_of(rasters)
    hits = []
    for br in branches:
        term = br.get("terminal")
        if term is None:
            cand_desc = f"-> {br.get('obf', '?')} (pending obfuscation)"
            evidence["candidates"].append(dict(desc=cand_desc, kind="pending_obf"))
            continue
        angle = G.direction_to_angle(term.get("dir"))
        hit = ray_or_none(sea, sy, sx, angle, max_dist) if term["kind"] in ("shore", "sea", "bay", "inlet", "bay_inlet") else None
        cand = dict(kind=term["kind"], dir=term.get("dir"), angle_deg=angle,
                    via_text=br.get("via_text"), hops=br.get("hops"), ray_hit=hit)
        evidence["candidates"].append(cand)
        if hit and hit["hit"]:
            hits.append((cand, hit["dist_px"]))
    hits.sort(key=lambda t: t[1])
    best = hits[0] if hits else None
    # if the two closest hits are within 15% of each other (or <=50px apart), the ray-cast signal
    # is too close to call -- say so rather than picking on noise
    too_close = (len(hits) >= 2 and
                 (hits[1][1] - hits[0][1]) <= max(50.0, 0.15 * hits[0][1]))
    if best is not None and not too_close:
        pick = best[0]
        evidence["proposed_pick"] = dict(kind=pick["kind"], dir=pick["dir"],
                                          reason=f"[PROPOSED] ray-cast toward '{pick['dir']}' hit open sea at "
                                                 f"{best[1]:.0f}px; the other candidate direction(s) did not "
                                                 f"(or were farther) within a {max_dist:.0f}px search radius.")
    elif best is not None and too_close:
        evidence["proposed_pick"] = None
        evidence["note"] = (f"[PROPOSED] inconclusive -- the two closest candidate directions hit open sea at "
                             f"comparably short distances ({hits[0][1]:.0f}px vs {hits[1][1]:.0f}px, within the "
                             f"tolerance used here); the ray-cast signal does not clearly favour one over the "
                             f"other. Left for the author to pick (R127-2 reading).")
    else:
        evidence["proposed_pick"] = None
        evidence["note"] = ("[PROPOSED] inconclusive -- neither candidate direction's ray-cast reached open "
                             "sea within the search radius; left for the author to pick (R127-2 reading).")
    log.append({"ambiguity_resolved": idx, "land": land_name, "pick": evidence.get("proposed_pick")})
    return evidence


def bind_terminal(term, sy, sx, rasters, max_dist):
    """Attach a bound point (and binding method) to a terminal dict, in place-returning a copy."""
    out = dict(term)
    kind = term["kind"]
    angle = G.direction_to_angle(term.get("dir"))
    out["angle_deg"] = angle
    out["compass"] = G.angle_to_compass8(angle)
    if kind in ("shore", "sea"):
        mask = sea_mask_of(rasters)
        hit = ray_or_none(mask, sy, sx, angle, max_dist) if angle is not None else G.nearest_true(mask, sy, sx, max_dist)
        out["bind"] = dict(method="ray_to_sea" if angle is not None else "nearest_sea", **(hit or {"hit": False}))
    elif kind in ("bay", "inlet", "bay_inlet"):
        mask = sea_mask_of(rasters)
        hit = ray_or_none(mask, sy, sx, angle, max_dist) if angle is not None else G.nearest_true(mask, sy, sx, max_dist)
        out["bind"] = dict(method="ray_to_sea_as_bay_proxy" if angle is not None else "nearest_sea_as_bay_proxy",
                            note="[PROPOSED] no distinct bay/inlet polygon source exists; the coastline point in "
                                 "the stated direction stands in for the named bay/inlet.", **(hit or {"hit": False}))
    elif kind == "fjords":
        mask = rasters.get("fjord_mask")
        if mask is None:
            out["bind"] = dict(method="none", hit=False, note="no fjord district raster for this sheet")
        else:
            hit = ray_or_none(mask, sy, sx, angle, max_dist) if angle is not None else G.nearest_true(mask, sy, sx, max_dist)
            out["bind"] = dict(method="ray_to_fjord_district" if angle is not None else "nearest_fjord_district",
                                **(hit or {"hit": False}))
    elif kind == "lake":
        mask = None if rasters.get("lake_id") is None else (rasters["lake_id"] > 0)
        if mask is None:
            out["bind"] = dict(method="none", hit=False, note="no lake raster for this sheet")
        else:
            hit = ray_or_none(mask, sy, sx, angle, max_dist) if angle is not None else G.nearest_true(mask, sy, sx, max_dist)
            if hit and hit["hit"]:
                lake_id = int(rasters["lake_id"][hit["y"], hit["x"]])
                hit = dict(hit, lake_id=lake_id)
            out["bind"] = dict(method="ray_to_lake" if angle is not None else "nearest_lake", **(hit or {"hit": False}))
    elif kind == "carrand":
        # Carrand Sea = AUTHOR_GAZETTEER_TABLES.md LP-CARRAND-A = the lp sheet's largest lake lobe,
        # confirmed = lake_id 1 in the lp partition's lake raster (lake_inventory.csv area ~4.0M km2,
        # matching canon's ~1.0-1.9M sq mi great-lake scale). [PROPOSED binding, by name match + scale]
        mask = None if rasters.get("lake_id") is None else (rasters["lake_id"] == 1)
        if mask is None:
            out["bind"] = dict(method="none", hit=False, note="no lake raster; cannot confirm Carrand=lake 1 here")
        else:
            hit = ray_or_none(mask, sy, sx, angle, max_dist) if angle is not None else G.nearest_true(mask, sy, sx, max_dist)
            out["bind"] = dict(method="ray_to_carrand_lake1", note="[PROPOSED] Carrand Sea == lp lake_id 1 "
                                "(AUTHOR_GAZETTEER_TABLES.md LP-CARRAND-A; scale match)", **(hit or {"hit": False}))
    else:
        out["bind"] = dict(method="none", hit=False)
    return out


def inject_obf_resolution(edges, obf_map, obf_evidence_by_key):
    """Mutates a land's already-plain-converted edges: every edge whose frm/to is an OBF:
    placeholder string present in obf_map gets that placeholder replaced by the resolved plain
    index, with a [PROPOSED] note recording the evidence key so the report can show it. Edges
    whose OBF has no resolution (shouldn't happen here, but handled) are left as pending_obf."""
    for e in edges:
        for role in ("frm", "to"):
            v = e[role]
            if isinstance(v, str) and v.startswith("OBF:") and v in obf_map:
                resolved = obf_map[v]
                e[role] = resolved
                e["obf_resolution"] = dict(placeholder=v, resolved_index=resolved,
                                            evidence_key=obf_evidence_by_key.get(v))


def compute(lands_dict, log=None, precomputed_obf=None):
    """Core pipeline, parameterized over the LANDS source so a patched copy (R128 corrections)
    can be run through the exact same machinery as the original R127 draft. Returns
    (all_results, report); writes nothing. `precomputed_obf` lets a caller reuse an
    already-computed (obf_report, obf_map, obf_evidence_by_key) tuple instead of recomputing the
    label-overlap render (obfuscation resolution does not depend on directives_data edges, so it is
    identical for the R127 and R128 passes -- recomputing is harmless but wasted work)."""
    if log is None:
        log = []
    cbc = RT.load_candidates_by_continent()
    lookup_by_land = {}
    for c in cbc["continents"]:
        lookup_by_land[(c["sheet"], c["continent_id"])] = {b["index"]: b for b in c["basins"]}

    if precomputed_obf is not None:
        obf_report, obf_map, obf_evidence_by_key = precomputed_obf
    else:
        import obfuscation as OBF
        obf_report = OBF.main_compute()
        obf_map = {}
        obf_evidence_by_key = {}
        for key in ("alturasia_cases", "arisca_ulthwain_cases"):
            for case in obf_report[key]:
                cands = case["overlap_candidates"]
                evkey = f"{case['land'][0]}:{case.get('obf') or case['near_index']}"
                if case["kind"] == "hidden" and case.get("obf") and cands:
                    top = cands[0]
                    resolved_plain = plain(top["other_label"])
                    obf_map[case["obf"]] = resolved_plain
                    obf_evidence_by_key[case["obf"]] = evkey
                obf_evidence_by_key[evkey] = dict(case, _resolved_plain=plain(cands[0]["other_label"]) if cands else None)

    all_results = {}
    report = {"per_land": [], "ambiguities_found": [], "palantine_exempt_check": None,
              "obfuscation": obf_report, "obf_map": obf_map}

    by_sheet = {}
    for key, land in lands_dict.items():
        by_sheet.setdefault(land["sheet"], []).append((key, land))

    for slug in RT.SHEET_ORDER:
        lands_here = by_sheet.get(slug, [])
        if not lands_here:
            continue
        rasters = load_sheet_rasters(slug, log)
        max_dist = MAX_DIST_FRAC * max(rasters["shape"])
        for key, land in lands_here:
            cid = land["continent_id"]
            lookup = lookup_by_land[(slug, cid)]
            edges, endorheic, bad_refs = build_land_graph(land)
            inject_obf_resolution(edges, obf_map, obf_evidence_by_key)
            valid_set = basins_total_to_valid_set(land["basins_total"])
            mentioned = mentioned_set(edges, endorheic)
            unaddressed = sorted(valid_set - mentioned, key=lambda s: int(s[1:]))
            chains = resolve_chains(edges, endorheic, valid_set)

            # resolve ambiguous (multi-branch) with geometry, and bind every terminal we can reach
            ambiguity_records = []
            bound_chains = {}
            for idx, res in chains.items():
                if res["status"] == "ambiguous":
                    ev = resolve_ambiguous_by_geometry(land["name"], idx, res["branches"], lookup,
                                                        rasters, max_dist, log)
                    ambiguity_records.append(ev)
                    b = lookup[idx]
                    for br in res["branches"]:
                        if br.get("terminal") is not None:
                            br["terminal_bound"] = bind_terminal(br["terminal"], b["sink_y"], b["sink_x"],
                                                                  rasters, max_dist)
                    bound_chains[idx] = res
                elif res["status"] == "chain":
                    b = lookup[idx]
                    res["terminal_bound"] = bind_terminal(res["terminal"], b["sink_y"], b["sink_x"],
                                                            rasters, max_dist)
                    bound_chains[idx] = res
                else:
                    bound_chains[idx] = res

            all_results[key[0] + "|" + str(key[1]) + "|" + key[2]] = dict(
                sheet=slug, continent_id=cid, name=land["name"], basins_total=land["basins_total"],
                edges=edges, endorheic=endorheic, bad_refs=bad_refs, unaddressed=unaddressed,
                chains=bound_chains,
            )
            report["per_land"].append(dict(
                land=land["name"], sheet=slug, continent_id=cid, basins_total=land["basins_total"],
                n_mentioned=len(mentioned), n_unaddressed=len(unaddressed), unaddressed=unaddressed,
                n_endorheic=len(endorheic), bad_refs=bad_refs,
                n_ambiguous=len(ambiguity_records),
            ))
            report["ambiguities_found"].extend(ambiguity_records)

        # drop this sheet's rasters before loading the next
        del rasters

    # Palantine "exempt candidates agreed" cross-check against lp_riftlands_exempt
    pal_lookup = lookup_by_land[("lp", 2)]
    pal_exempt_plain = sorted([b["index"] for b in pal_lookup.values() if b["exempt"]],
                               key=lambda s: int(s[1:]))
    pal_exempt_basin_ids = sorted(int(b["basin_id"]) for b in pal_lookup.values() if b["exempt"])
    riftlands_ids = sorted(int(k) for k in cbc["lp_riftlands_exempt"].keys())
    pal_key = "lp|2|Palantine"
    pal_land = lands_dict[("lp", 2, "Palantine")]
    pal_valid = basins_total_to_valid_set(pal_land["basins_total"])
    pal_mentioned = mentioned_set(*build_land_graph(pal_land)[:2])
    pal_unaddressed = sorted(pal_valid - pal_mentioned, key=lambda s: int(s[1:]))
    report["palantine_exempt_check"] = dict(
        unaddressed_P_indices=pal_unaddressed,
        exempt_basin_ids_from_candidates_json=pal_exempt_basin_ids,
        riftlands_exempt_ids_top_level=riftlands_ids,
        exempt_plain_indices=pal_exempt_plain,
        ids_match=(pal_exempt_basin_ids == riftlands_ids),
        unaddressed_equals_exempt=(set(pal_unaddressed) == set(pal_exempt_plain)),
        conclusion=("[PROPOSED] 'exempt candidates agreed' (R127-1) == the 5 unaddressed Palantine "
                    "P-indices, which are exactly the 5 R127-1 Riftlands-exempt basins -- confirmed by "
                    "id match." if (pal_exempt_basin_ids == riftlands_ids and
                                     set(pal_unaddressed) == set(pal_exempt_plain))
                    else "MISMATCH -- needs the author's attention, see ids above."),
    )

    return all_results, report


def main():
    log = []
    t_wall0 = time.time()
    all_results, report = compute(DD.LANDS, log)

    with open(RT.WORKDIR / "routing_core_results.json", "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, default=str)
    with open(RT.WORKDIR / "routing_core_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    with open(RT.WORKDIR / "routing_core_timing.json", "w", encoding="utf-8") as f:
        json.dump(dict(log=log, total_wall_s=round(time.time() - t_wall0, 2),
                        peak_rss_mb=round(RT.peak_mb(), 1)), f, indent=2)
    print("wall", round(time.time() - t_wall0, 2), "peak_mb", round(RT.peak_mb(), 1))


if __name__ == "__main__":
    main()
