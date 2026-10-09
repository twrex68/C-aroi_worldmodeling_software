"""finalize.py -- reshapes routing_core_results.json + routing_core_report.json (plain "C#"
index space) into the two brief-named deliverables:
  basin_routing_draft.json   -- the full per-basin routing graph, author-facing labels (Cn/An/Un/
                                 Pn/Ln), directive_text, chain order, terminal kind + bound point,
                                 resolved obfuscation ids, status flags.
  routing_parse_report.json  -- per-continent counts, unaddressed basins, obfuscation evidence,
                                 the C17-style ambiguity findings (incl. the two beyond R127-2).
Both are DERIVED, read-only w.r.t. routing_core's outputs; this script writes no raster, just JSON.
"""
import json

import rt_lib as RT

TAGS = {"lp": {1: "L", 2: "P"}, "arisca_ulthwain": {1: "U", 2: "A"}}


def display_label(sheet, cid, plain_idx):
    tag = TAGS.get(sheet, {}).get(cid, "")
    return f"{tag}{plain_idx[1:]}" if tag else plain_idx


def conv_hops(sheet, cid, hops):
    return [display_label(sheet, cid, h) for h in hops]


def conv_node(sheet, cid, node):
    if isinstance(node, dict):
        return node
    return display_label(sheet, cid, node)


def latlon_or_none(slug, y, x):
    if y is None or x is None:
        return None
    try:
        g = RT.sheet_geom(slug)
        lat, lon = g.latlon(y, x)
        return dict(lat=round(float(lat), 3), lon=round(float(lon) % 360, 3))
    except Exception:
        return None


def summarize_terminal(sheet, terminal_bound):
    if terminal_bound is None:
        return None
    bind = terminal_bound.get("bind", {})
    point = None
    if bind.get("hit"):
        point = dict(native_y=bind.get("y"), native_x=bind.get("x"))
        ll = latlon_or_none(sheet, bind.get("y"), bind.get("x"))
        if ll:
            point.update(ll)
        if "lake_id" in bind:
            point["lake_id"] = bind["lake_id"]
    return dict(kind=terminal_bound.get("kind"), dir=terminal_bound.get("dir"),
                compass=terminal_bound.get("compass"), note=terminal_bound.get("note"),
                bind_method=bind.get("method"), point=point)


def basin_entry(sheet, cid, idx, chain_res, land, lookup):
    b = lookup.get(idx)
    disp = display_label(sheet, cid, idx)
    out = dict(index=disp, plain_index=idx, basin_id=b["basin_id"] if b else None,
               sink_y=b["sink_y"] if b else None, sink_x=b["sink_x"] if b else None,
               lat=b["lat"] if b else None, lon=b["lon"] if b else None,
               area_km2=b["area_km2"] if b else None, volume_km3=b["volume_km3"] if b else None)
    if chain_res is None:
        out["status"] = "unaddressed"
        out["directive_text"] = None
        return out
    status = chain_res["status"]
    out["status"] = status
    if status == "endorheic":
        out["chain"] = conv_hops(sheet, cid, chain_res["hops"])
        out["quality"] = chain_res.get("quality")
    elif status == "chain":
        out["chain"] = conv_hops(sheet, cid, chain_res["hops"])
        out["terminal"] = summarize_terminal(sheet, chain_res.get("terminal_bound"))
        out["directive_text"] = chain_res.get("via_text")
    elif status == "continues_to_ambiguous":
        out["chain"] = conv_hops(sheet, cid, chain_res["hops"])
        out["depends_on"] = display_label(sheet, cid, chain_res["basin"])
    elif status == "ambiguous":
        out["chain"] = [disp]
        out["branches"] = []
        pick = chain_res.get("_proposed_pick")  # injected by main() from ambiguities_found
        for br in chain_res["branches"]:
            bo = dict(hops=conv_hops(sheet, cid, br.get("hops", [])), via_text=br.get("via_text"))
            if br.get("terminal") is not None:
                bo["terminal"] = summarize_terminal(sheet, br.get("terminal_bound"))
                bo["is_proposed_pick"] = bool(pick and pick.get("kind") == br["terminal"].get("kind")
                                               and pick.get("dir") == br["terminal"].get("dir"))
            if br.get("obf"):
                bo["pending_obf"] = br["obf"]
            out["branches"].append(bo)
        out["ambiguity_resolved"] = bool(pick)
    elif status in ("no_outgoing_edge", "cycle"):
        out["chain"] = conv_hops(sheet, cid, chain_res.get("hops", [idx]))
    if "via_text" not in out and chain_res.get("via_text"):
        out["directive_text"] = chain_res["via_text"]
    return out


def main():
    core = json.load(open(RT.WORKDIR / "routing_core_results.json", encoding="utf-8"))
    report = json.load(open(RT.WORKDIR / "routing_core_report.json", encoding="utf-8"))
    cbc = RT.load_candidates_by_continent()
    lookup_by_land = {}
    for c in cbc["continents"]:
        lookup_by_land[(c["sheet"], c["continent_id"])] = {b["index"]: b for b in c["basins"]}

    draft = {"generated_by": "builder_RT/finalize.py", "source_ruling": "AUTHOR_RULINGS_2026-10-04_R127.md",
             "obf_map": report["obf_map"], "continents": {}}

    pick_by_land_idx = {}
    for a in report["ambiguities_found"]:
        pick_by_land_idx[(a["land"], a["index"])] = a.get("proposed_pick")

    for key, land in core.items():
        sheet, cid_s, name = key.split("|")
        cid = int(cid_s)
        lookup = lookup_by_land[(sheet, cid)]
        basins_out = {}
        chains = land["chains"]
        all_idx = [f"C{i}" for i in range(1, land["basins_total"] + 1)]
        for idx in all_idx:
            disp = display_label(sheet, cid, idx)
            res = chains.get(idx)
            if res is not None and res.get("status") == "ambiguous":
                res["_proposed_pick"] = pick_by_land_idx.get((name, idx))
            basins_out[disp] = basin_entry(sheet, cid, idx, res, land, lookup)
        # mark exempt (Palantine Riftlands) / moot (Polnaria) basins explicitly
        if sheet == "lp" and cid == 2:
            for idx in report["palantine_exempt_check"]["exempt_plain_indices"]:
                disp = display_label(sheet, cid, idx)
                basins_out[disp]["status"] = "exempt_riftlands"
                basins_out[disp]["note"] = ("R127-1 'Palantine's five Riftlands exemptions are agreed' -- "
                                             "this basin is one of the 5 R124/R116-era exempt Riftlands "
                                             "sub-basins (candidates_by_continent.json); confirmed by basin_id "
                                             "match against lp_riftlands_exempt. No outlet route needed.")
        if sheet == "polnaria":
            for disp, entry in basins_out.items():
                entry["status"] = "moot_polar"
                entry["note"] = ("R127-1 'Polnaria: moot' (south polar, ice cap) -- Polnaria's basins stay "
                                  "as built and recorded; no outlet work (impl.).")
        draft["continents"][key] = dict(sheet=sheet, continent_id=cid, name=name,
                                         basins_total=land["basins_total"], basins=basins_out,
                                         bad_refs=land.get("bad_refs", []))

    with open(RT.WORKDIR / "basin_routing_draft.json", "w", encoding="utf-8") as f:
        json.dump(draft, f, indent=2, ensure_ascii=False, default=str)

    # ---- routing_parse_report.json ----------------------------------------------------------
    parse_report = {
        "source_ruling": "AUTHOR_RULINGS_2026-10-04_R127.md",
        "per_continent": [],
        "unaddressed_by_continent": {},
        "obfuscation_resolutions": [],
        "ambiguities": [],
        "palantine_exempt_check": report["palantine_exempt_check"],
        "unparsed_fragments": [],
        "transcription_typos_noted": [
            "Alturëasia: 'c8 drains to c6 whixh drains north and west' -- 'whixh' read as 'which'.",
            "Alturëasia: 'C32 deains to c16' -- 'deains' read as 'drains'.",
            "Alturëasia: 'C21 drains into c1 .' (stray space before the period) -- read as a plain full stop, not a second clause.",
            "Kal Torith: 'C2 drains drains south east to the bay' -- duplicated word 'drains' read once.",
            "Ela Tarëm: 'C21 drains west across the plains to the shore..' (double period) -- read as a plain full stop.",
            "Every basin index in R127-1 is written lower- or upper-case inconsistently (e.g. 'c5' vs 'C5'); "
            "read as case-insensitive throughout, matching the plate labels (which are always upper-case).",
        ],
    }
    for pl in report["per_land"]:
        disp_unaddr = [display_label(pl["sheet"], pl["continent_id"], i) for i in pl["unaddressed"]]
        parse_report["per_continent"].append(dict(
            land=pl["land"], sheet=pl["sheet"], continent_id=pl["continent_id"],
            basins_total=pl["basins_total"], n_mentioned=pl["n_mentioned"],
            n_unaddressed=pl["n_unaddressed"], unaddressed=disp_unaddr,
            n_endorheic=pl["n_endorheic"], n_ambiguous=pl["n_ambiguous"], bad_refs=pl["bad_refs"],
        ))
        parse_report["unaddressed_by_continent"][pl["land"]] = disp_unaddr

    for key in ("alturasia_cases", "arisca_ulthwain_cases"):
        for case in report["obfuscation"][key]:
            sheet = case["land"][0]
            cid = case["land"][1]
            cands = [dict(c, other_display=display_label(sheet, cid, c["other_label"]))
                     for c in case["overlap_candidates"]]
            if case["kind"] == "hidden":
                interp = (f"[PROPOSED] the hidden basin is {cands[0]['other_display']} -- its label "
                          f"overlaps {case['near_index']}'s at the rendered font size "
                          f"({cands[0]['overlap_px2']:.0f}px^2, centroids {cands[0]['centroid_dist_px']:.0f}px "
                          f"apart), and it is otherwise unaddressed anywhere else in R127-1's text."
                          if cands else "[PROPOSED] no overlapping label found near this anchor -- unresolved.")
            else:  # uncertain_label (C37) -- the index IS written; check whether its own label is clean
                interp = (f"[PROPOSED] no misidentification found -- C37's label overlaps only its OWN "
                           f"narrative neighbours ({', '.join(c['other_display'] for c in cands)}), which "
                           f"the same sentence already names (C42 -> C37 -> C26); this is consistent with "
                           f"C37 sitting between them on the map, not with C37 being a misread of some other "
                           f"basin. The author's '(?obfuscated)' flag is read as read-difficulty in a crowded "
                           f"spot, not wrong identity." if cands else
                           "[PROPOSED] C37's label has no detected overlap -- the uncertainty flag is "
                           "unexplained by this check; read as written.")
            parse_report["obfuscation_resolutions"].append(dict(
                land=case["land"][2], sheet=sheet, kind=case["kind"], near_index=case["near_index"],
                excluded_index=case.get("excluded_index"), author_text=case["author_text"],
                evidence_note=case["note"], overlap_candidates=cands,
                proposed_resolution=(cands[0]["other_display"] if (cands and case["kind"] == "hidden") else None),
                interpretation=interp,
            ))

    for a in report["ambiguities_found"]:
        parse_report["ambiguities"].append(dict(
            land=a.get("land"), index=display_label(
                [pl["sheet"] for pl in report["per_land"] if pl["land"] == a.get("land")][0],
                [pl["continent_id"] for pl in report["per_land"] if pl["land"] == a.get("land")][0],
                a["index"]),
            basin_id=a["basin_id"], existing_spill_target=a.get("existing_spill_target"),
            existing_spill_compass=a.get("existing_spill_compass"),
            candidates=[dict(kind=c.get("kind"), dir=c.get("dir"),
                              dist_px=(c.get("ray_hit") or {}).get("dist_px")) for c in a["candidates"]],
            proposed_pick=a.get("proposed_pick"), note=a.get("note"),
        ))

    with open(RT.WORKDIR / "routing_parse_report.json", "w", encoding="utf-8") as f:
        json.dump(parse_report, f, indent=2, ensure_ascii=False, default=str)

    print("wrote basin_routing_draft.json and routing_parse_report.json")


if __name__ == "__main__":
    main()
