"""finalize_r128.py -- builds basin_routing_final.json + routing_parse_report_final.json from
the ORIGINAL R127 core results (routing_core_results.json / routing_core_report.json -- untouched)
merged with the R128-patched results for the 5 affected lands (routing_core_results_r128.json /
routing_core_report_r128.json, from build_r128.py). Does not read or write basin_routing_draft.json
or routing_parse_report.json -- those stay exactly as handed back for R127.
"""
import json

import finalize as F
import rt_lib as RT

R128_LAND_KEYS = {
    "arisca_ulthwain|2|Arisca", "arisca_ulthwain|1|Ulthwain",
    "kal_ushar|1|Kal Ushar", "karas_guran|1|Karas Guran", "lp|1|Lishan",
}
OPEN_BASINS = {("karas_guran", 1, "C17"), ("arisca_ulthwain", 1, "C8")}  # (sheet, cid, plain_index)
AUTHORED_OBF = {("alturasia", 1, "C45"), ("alturasia", 1, "C44"), ("alturasia", 1, "C24"),
                ("alturasia", 1, "C37"), ("arisca_ulthwain", 2, "C11")}
AUTHORED_AMBIG_RESOLVED = {("kal_ushar", 1, "C17"), ("karas_guran", 1, "C1")}


def basin_entry_r128(sheet, cid, idx, chain_res, land, lookup):
    if chain_res is not None and chain_res.get("status") == "split_two_outlets":
        b = lookup.get(idx)
        disp = F.display_label(sheet, cid, idx)
        out = dict(index=disp, plain_index=idx, basin_id=b["basin_id"] if b else None,
                   sink_y=b["sink_y"] if b else None, sink_x=b["sink_x"] if b else None,
                   lat=b["lat"] if b else None, lon=b["lon"] if b else None,
                   area_km2=b["area_km2"] if b else None, volume_km3=b["volume_km3"] if b else None)
        out["status"] = "split_two_outlets"
        out["chain"] = [disp]
        out["terminals"] = [dict(terminal=F.summarize_terminal(sheet, t["terminal_bound"]),
                                  via_text=t["via_text"]) for t in chain_res["terminals"]]
        out["directive_text"] = chain_res["terminals"][0]["via_text"]
        out["note"] = chain_res["note"]
        return out
    return F.basin_entry(sheet, cid, idx, chain_res, land, lookup)


def main():
    core_r127 = json.load(open(RT.WORKDIR / "routing_core_results.json", encoding="utf-8"))
    report_r127 = json.load(open(RT.WORKDIR / "routing_core_report.json", encoding="utf-8"))
    core_r128 = json.load(open(RT.WORKDIR / "routing_core_results_r128.json", encoding="utf-8"))
    report_r128 = json.load(open(RT.WORKDIR / "routing_core_report_r128.json", encoding="utf-8"))

    # merge: R128's 5 lands override the R127 set; the other 8 lands pass through unchanged
    merged_core = dict(core_r127)
    for k in R128_LAND_KEYS:
        merged_core[k] = core_r128[k]
    merged_per_land = []
    for pl in report_r127["per_land"]:
        key = f"{pl['sheet']}|{pl['continent_id']}|{pl['land']}"
        if key in R128_LAND_KEYS:
            match = [p for p in report_r128["per_land"] if p["land"] == pl["land"]][0]
            merged_per_land.append(match)
        else:
            merged_per_land.append(pl)

    cbc = RT.load_candidates_by_continent()
    lookup_by_land = {}
    for c in cbc["continents"]:
        lookup_by_land[(c["sheet"], c["continent_id"])] = {b["index"]: b for b in c["basins"]}

    pick_by_land_idx = {}
    for a in report_r127["ambiguities_found"]:
        pick_by_land_idx[(a["land"], a["index"])] = a.get("proposed_pick")

    final = {"generated_by": "builder_RT/finalize_r128.py", "source_rulings":
             ["AUTHOR_RULINGS_2026-10-04_R127.md", "AUTHOR_RULINGS_2026-10-04_R128.md"],
             "ledger_status": "author_confirmed_R128 (except the two OPEN rows)",
             "obf_map": report_r127["obf_map"],
             "continents": {}}

    for key, land in merged_core.items():
        sheet, cid_s, name = key.split("|")
        cid = int(cid_s)
        lookup = lookup_by_land[(sheet, cid)]
        basins_out = {}
        chains = land["chains"]
        all_idx = [f"C{i}" for i in range(1, land["basins_total"] + 1)]
        for idx in all_idx:
            disp = F.display_label(sheet, cid, idx)
            res = chains.get(idx)
            if res is not None and res.get("status") == "ambiguous":
                res["_proposed_pick"] = pick_by_land_idx.get((name, idx))
            entry = basin_entry_r128(sheet, cid, idx, res, land, lookup)
            # --- R128 bookkeeping: open rows, authored confirmations -----------------------
            if (sheet, cid, idx) in OPEN_BASINS:
                entry["status"] = "OPEN_no_directive"
                entry["ruling_status"] = "OPEN_no_directive"
                entry["note"] = ("R128-2: still open -- no directive covers this basin in R127 or "
                                  "R128; a one-word directive closes it. Shown grey with '?'.")
            else:
                entry["ruling_status"] = "author_confirmed_R128"
                if (sheet, cid, idx) in AUTHORED_OBF:
                    entry["authored_r128"] = True
                    if entry.get("note"):
                        entry["note"] = entry["note"].replace("[PROPOSED]", "[AUTHORED R128]")
                if (sheet, cid, idx) in AUTHORED_AMBIG_RESOLVED:
                    entry["authored_r128"] = True
                    entry["ambiguity_resolved_by"] = "author (R128), not geometry alone"
            basins_out[disp] = entry
        if sheet == "lp" and cid == 2:
            for idx in report_r127["palantine_exempt_check"]["exempt_plain_indices"]:
                disp = F.display_label(sheet, cid, idx)
                basins_out[disp]["status"] = "exempt_riftlands"
                basins_out[disp]["ruling_status"] = "author_confirmed_R128"
                basins_out[disp]["note"] = ("R127-1 'Palantine's five Riftlands exemptions are agreed' -- "
                                             "confirmed by basin_id match against lp_riftlands_exempt. "
                                             "No outlet route needed.")
        if sheet == "polnaria":
            for disp, entry in basins_out.items():
                entry["status"] = "moot_polar"
                entry["ruling_status"] = "author_confirmed_R128"
                entry["note"] = "R127-1 'Polnaria: moot' -- no outlet work."
        final["continents"][key] = dict(sheet=sheet, continent_id=cid, name=name,
                                         basins_total=land["basins_total"], basins=basins_out,
                                         bad_refs=land.get("bad_refs", []))

    with open(RT.WORKDIR / "basin_routing_final.json", "w", encoding="utf-8") as f:
        json.dump(final, f, indent=2, ensure_ascii=False, default=str)

    # ---- routing_parse_report_final.json -----------------------------------------------------
    parse_report = {
        "source_rulings": ["AUTHOR_RULINGS_2026-10-04_R127.md", "AUTHOR_RULINGS_2026-10-04_R128.md"],
        "per_continent": [], "open_basins": [], "kept_endorheic_by_continent": {},
    }
    for pl in merged_per_land:
        key = f"{pl['sheet']}|{pl['continent_id']}|{pl['land']}"
        cont_basins = final["continents"][key]["basins"]
        # true OPEN = status OPEN_no_directive only (distinct from exempt_riftlands / moot_polar,
        # which also used to show up in the old R127 "unaddressed" field but are not gaps)
        true_open = sorted([b["index"] for b in cont_basins.values() if b["status"] == "OPEN_no_directive"],
                            key=lambda s: int("".join(ch for ch in s if ch.isdigit())))
        parse_report["per_continent"].append(dict(
            land=pl["land"], sheet=pl["sheet"], continent_id=pl["continent_id"],
            basins_total=pl["basins_total"], n_mentioned=pl["n_mentioned"],
            n_open=len(true_open), open=true_open, n_endorheic=pl["n_endorheic"],
        ))
        for d in true_open:
            parse_report["open_basins"].append(dict(land=pl["land"], index=d))

    # kept-endorheic set as the final json now carries it: the TRUE terminal is the basin whose own
    # chain is just itself (a feeder's chain ends at the terminal too and also carries
    # status=="endorheic", so "chain == [index]" is what singles out the terminal, not the feeders)
    kept = {}
    for key, cont in final["continents"].items():
        direct = [b["index"] for b in cont["basins"].values()
                  if b.get("status") == "endorheic" and b.get("chain") == [b["index"]]]
        if direct:
            kept[cont["name"]] = sorted(set(direct), key=lambda s: int("".join(ch for ch in s if ch.isdigit())))
    parse_report["kept_endorheic_by_continent"] = kept

    # R128: "the four obfuscation readings (C45, C44, C24, A11; C37 as written) are now AUTHORED"
    parse_report["obfuscation_authored_by_r128"] = [
        dict(land="Altruëasia", resolved="C45", near="C48", status="AUTHORED (R128)"),
        dict(land="Altruëasia", resolved="C44", near="C46", status="AUTHORED (R128)"),
        dict(land="Altruëasia", resolved="C24", near="C41", status="AUTHORED (R128)"),
        dict(land="Altruëasia", resolved="C37 (as written)", near="C42/C26", status="AUTHORED (R128)"),
        dict(land="Arisca", resolved="A11", near="A12", status="AUTHORED (R128)"),
    ]
    parse_report["ambiguities_authored_by_r128"] = [
        dict(land="Kal Ushar", index="C17", pick="east", status="AUTHORED (R128) -- \"c17 proposed (green) is correct\""),
        dict(land="Karas Guran", index="C1", pick="east", status="AUTHORED (R128) -- \"c1 proposed drainage (green) is correct\""),
    ]
    parse_report["open_basins_detail"] = [
        dict(land="Karas Guran", index="C17", status="OPEN_no_directive"),
        dict(land="Ulthwain", index="U8", status="OPEN_no_directive"),
    ]
    parse_report["lishan_split_basin"] = dict(
        land="Lishan", index="L4", status="split_two_outlets",
        note="Drains both ways at its internal valley divide -- part south to the sea, part west "
             "to the shore; the outlet stage splits the basin at its internal watershed.")

    with open(RT.WORKDIR / "routing_parse_report_final.json", "w", encoding="utf-8") as f:
        json.dump(parse_report, f, indent=2, ensure_ascii=False, default=str)

    print("wrote basin_routing_final.json and routing_parse_report_final.json")


if __name__ == "__main__":
    main()
