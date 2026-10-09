"""build_r128.py -- applies AUTHOR_RULINGS_2026-10-04_R128.md's corrections on top of the R127
draft, WITHOUT touching the R127 files (basin_routing_draft.json, routing_parse_report.json,
routing_core_results.json/report.json stay exactly as they were). Produces:
  basin_routing_final.json    -- full ledger with R128 applied, status "author_confirmed_R128"
                                  except the two still-OPEN basins (Karas Guran C17, Ulthwain U8).
  routing_parse_report_final.json -- post-R128 counts + the OPEN list.

Method: deep-copy the 5 affected LANDS entries (Arisca, Ulthwain, Kal Ushar, Karas Guran, Lishan)
from directives_data.LANDS, apply R128's edits as plain edge-list patches (same E()/T() shapes the
rest of the module uses), splice them back into a full copy of DD.LANDS (Palantine and the other 6
sheets unchanged), and run the SAME routing_core.compute() pipeline used for R127 -- so chains,
ambiguity geometry and terminal binding are re-derived by the identical, already-proven machinery,
not hand-patched. Lishan L4's authored split-outlet is the one case the normal one-edge-per-basin
graph can't express; it is removed from the edge graph (so the normal pass leaves it with no
outgoing edge) and then given its own dual-terminal record afterward, bound by the same
cone-ray-cast method as every other terminal.
"""
import copy
import json

import directives_data as DD
import geom_ops as G
import routing_core as RC
import rt_lib as RT


def e(frm, to, text, implicit=False, note=None):
    return DD.E(frm, to, text, implicit=implicit, note=note)


T = DD.T


def patch_lands():
    lands = copy.deepcopy(DD.LANDS)

    # ---- Arisca: A2 -> A8 (then A8 south to the fjords, unchanged). Endorheic keep WITHDRAWN. ---
    ar = lands[("arisca_ulthwain", 2, "Arisca")]
    ar["endorheic"] = [en for en in ar["endorheic"] if en["index"] not in ("A1", "A2")]
    ar["edges"] = [ed for ed in ar["edges"]]  # keep A1->A2, A9/A4/A3->A1, A8->fjords as-is
    ar["edges"].append(e("A2", "A8", "R128: \"for arisca, a2 flows to a8 instead.\""))

    # ---- Ulthwain: U3 -> west into the SAME hooked bay U14->U4 and U12 use (not south/fjords) ---
    ul = lands[("arisca_ulthwain", 1, "Ulthwain")]
    ul["edges"] = [ed for ed in ul["edges"] if not (ed["frm"] == "U3")]
    ul["edges"].append(e("U3", T("bay", "west", note="hooked bay -- R128: same terminal as U4/U12"),
                          "R128: \"u3 west to the hooked bay on ulthwain.\""))

    # ---- Kal Ushar: C17 = east only (authored, drop the south branch). C16 -> south (fill gap). --
    ku = lands[("kal_ushar", 1, "Kal Ushar")]
    ku["edges"] = [ed for ed in ku["edges"] if ed["frm"] != "C17"]
    ku["edges"].append(e("C17", T("shore", "east"),
                          "R128: \"For kal ushar c17 proposed (green) is correct.\""))
    ku["edges"].append(e("C16", T("shore", "south"), "R128: \"C16 drains south to the shore.\""))

    # ---- Karas Guran: C12->C15->C16(->east, unchanged). C1=east only. C4->north (fill gap). ------
    kg = lands[("karas_guran", 1, "Karas Guran")]
    kg["edges"] = [ed for ed in kg["edges"]
                   if not (ed["frm"] == "C12")            # old C12 -> shore(east/north)
                   and not (ed["frm"] == "C15")            # old C15 -> C1
                   and not (ed["frm"] == "C1" and isinstance(ed["to"], dict) and ed["to"].get("dir") == "west")]
    kg["edges"].append(e("C12", "C15", "R128: \"c12 drains to c15 .\""))
    kg["edges"].append(e("C15", "C16", "R128: \"c15 drains to c16 not c1.\""))
    kg["edges"].append(e("C4", T("shore", "north"), "R128: \"for c4 drain north to the shore.\""))
    # C1's remaining edge is the original "C1 flows east to the shore..." -- now its only route.
    # C16's original "C16 flows east to the shore." stays, now also fed by C15.

    # ---- Lishan: L4 becomes a split (removed from the normal graph, handled after compute()). ---
    #      L2 -> L3 (not L4); L3 -> west to the closest shore (fills L3's gap).
    li = lands[("lp", 1, "Lishan")]
    li["edges"] = [ed for ed in li["edges"] if ed["frm"] not in ("L4", "L2")]
    li["edges"].append(e("L2", "L3", "R128: \"L2 drains to l3 which drains west to the closest shore not to l4.\""))
    li["edges"].append(e("L3", T("shore", "west", note="closest shore -- R128 fill"),
                          "R128: \"L2 drains to l3 which drains west to the closest shore not to l4.\""))

    return lands


def main():
    log = []
    lands = patch_lands()

    # reuse the exact obfuscation evidence computed for R127 (identical inputs: depression labels
    # + candidates_by_continent.json; independent of the directives_data edits above) rather than
    # re-rendering the label-overlap figures a second time.
    import obfuscation as OBF
    obf_report = OBF.main_compute()
    obf_map, obf_evidence_by_key = {}, {}
    for key in ("alturasia_cases", "arisca_ulthwain_cases"):
        for case in obf_report[key]:
            cands = case["overlap_candidates"]
            evkey = f"{case['land'][0]}:{case.get('obf') or case['near_index']}"
            if case["kind"] == "hidden" and case.get("obf") and cands:
                obf_map[case["obf"]] = RC.plain(cands[0]["other_label"])
                obf_evidence_by_key[case["obf"]] = evkey
            obf_evidence_by_key[evkey] = dict(case, _resolved_plain=RC.plain(cands[0]["other_label"]) if cands else None)

    all_results, report = RC.compute(lands, log, precomputed_obf=(obf_report, obf_map, obf_evidence_by_key))

    # ---- Ulthwain U3: bind to the SAME hooked-bay point U4 (plain C4) already uses, rather than
    #      U3's own independent ray-cast (which lands ~250px away in the same cove but not
    #      identical) -- the author said "the hooked bay", i.e. one place, not three nearby ones.
    ul_key = "arisca_ulthwain|1|Ulthwain"
    ul_chains = all_results[ul_key]["chains"]
    u4_bind = ul_chains["C4"]["terminal_bound"]["bind"]
    u3_tb = ul_chains["C3"]["terminal_bound"]
    u3_tb["bind"] = dict(u4_bind, note=(u4_bind.get("note", "") +
                          " [R128: U3 bound to the same point as U4/U12's hooked bay, not its own "
                          "independent ray-cast]"))

    # ---- Lishan L4 special case: split_two_outlets, bound both ways from its own sink -----------
    li_key = "lp|1|Lishan"
    li_res = all_results[li_key]
    cbc = RT.load_candidates_by_continent()
    lishan_lookup = {b["index"]: b for c in cbc["continents"]
                     if c["sheet"] == "lp" and c["continent_id"] == 1 for b in c["basins"]}
    b = lishan_lookup["C4"]  # plain index for L4
    rasters = RC.load_sheet_rasters("lp", log)
    max_dist = RC.MAX_DIST_FRAC * max(rasters["shape"])
    term_south = T("sea", "south")
    term_west = T("shore", "west")
    bound_south = RC.bind_terminal(term_south, b["sink_y"], b["sink_x"], rasters, max_dist)
    bound_west = RC.bind_terminal(term_west, b["sink_y"], b["sink_x"], rasters, max_dist)
    li_res["chains"]["C4"] = {
        "status": "split_two_outlets", "hops": ["C4"],
        "terminals": [
            dict(terminal=term_south, terminal_bound=bound_south,
                 via_text="R128: \"For Lishan l4 can drain both ways depending on side of valley.\""),
            dict(terminal=term_west, terminal_bound=bound_west,
                 via_text="R128: \"For Lishan l4 can drain both ways depending on side of valley.\""),
        ],
        "note": "R128: drains BOTH ways, split at its internal valley divide (part south to the "
                "sea, part west to the shore); the outlet stage splits the basin at its internal "
                "watershed and gives each side its outlet.",
    }
    li_res["unaddressed"] = [x for x in li_res["unaddressed"] if x != "C4"]
    for pl in report["per_land"]:
        if pl["land"] == "Lishan":
            pl["unaddressed"] = [x for x in pl["unaddressed"] if x != "C4"]
            pl["n_unaddressed"] = len(pl["unaddressed"])
            pl["n_mentioned"] += 1

    with open(RT.WORKDIR / "routing_core_results_r128.json", "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, default=str)
    with open(RT.WORKDIR / "routing_core_report_r128.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    with open(RT.WORKDIR / "build_r128_timing.json", "w", encoding="utf-8") as f:
        json.dump(dict(log=log, peak_rss_mb=round(RT.peak_mb(), 1)), f, indent=2)
    print("build_r128 core done, peak_mb", round(RT.peak_mb(), 1))


if __name__ == "__main__":
    main()
