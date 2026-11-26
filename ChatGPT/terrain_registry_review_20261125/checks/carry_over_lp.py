"""Regenerate the S1 LP carry-over inventory from the registry and prior assignments."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
REGISTRY = ROOT / "ChatGPT/world_model/obligations/REGISTRY.json"
PRIOR = ROOT / "ChatGPT/terrain_progress_audit_20261124/CARRY_OVER_LP.json"
APPROVAL = ROOT / "ChatGPT/world_model/profiles/carrand_middle_elevation_approval_v1.json"
LEDGER = "v3_new_world/modeling/intermediates/rf1/basin_routing_20261004_v1/basin_routing_final.json"
UNCARRIED = {"STAGED_CONTROL", "DESIGN_PAYLOAD", "RULING_ONLY", "NOT_CARRIED", "HYDROLOGY_LAYER"}
BIND = "S3 Bindings: boundaries and classes"
LAKE = "S5 Lake country operator"
DRAIN = "S4 Drainage routing controls"
MOUNTAIN = "S5 Mountain operators: type and front side"
NEW_PLACES = {
    "OBL-R44-2": (BIND, "In the island membership table, verify LP-ISL-097 belongs to the Isles of Fain and ARC-03 contains four members. Check the sole Farhold/Titha hotspot against the volcanic register."),
    "OBL-FRONT-SEAFLOOR-2026-11-25": (MOUNTAIN, "Check west fronts on LP-R04 and LP-R05 and west hinterland on LP-R03. In the confirmed intervening plain, check base elevations of 3,000 to 5,000 ft with R23 variance. Its mapped extent awaits the author."),
    "OBL-E021-2026-11-25": (BIND, "Within the confirmed inter-range part of LP-E021, inspect geographic variety and test the ruled sea-floor plain base. Its northern extent requires a decision."),
    "OBL-LAKE-COUNTRY-2026-11-25": (LAKE, "Test class membership by about 125 miles from the four named shores and check the lake-country plains against the 500 m lower bound."),
}
# The expected immediate destinations transcribe R127, R128 and D-102 independently of the registry.
DIRECT = {"L1": "NW shore", "L3": "W shore", "L4": "S sea|W shore", "L5": "SW sea",
          "L7": "NE lake", "P1": "E lake", "P4": "N carrand", "P6": "E shore", "P7": "SE bay",
          "P9": "E shore", "P11": "NE lake", "P12": "E shore", "P14": "NE shore"}
CHAINS = {"L2": "L3", "L6": "L7"}
EXEMPT = {"P3", "P5", "P8", "P10", "P13"}
PARENT_TESTS = {
    "OBL-R104-4": "On LP retain closure for P2. Trace P1 east to the lake and P4 north to Carrand under D-102.",
    "OBL-R127-1-Lishan": "Trace the seven Lishan basin directives with the R128 corrections and check zero kept closed basins.",
    "OBL-R127-1-Palantine": "Trace eight routed Palantine basins to their immediate receivers, check P2 stays closed and preserve the five outlet exemptions.",
    "OBL-R128-1-Lishan": "Trace L2 into L3 and L3 west to the closest shore. Trace the separate sides of L4 to its south and west outlets.",
    "OBL-carrand-middle-elevation-approval-v1": "Check the four individual water stages, each surrounding plain mean and the selected guide gradient against the middle-family design.",
}


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify_route(row, basins):
    route = row["routing"]
    code = route["basin"]
    basin = basins[code]
    status = basin["status"]
    check(route["label"] == int(basin["basin_id"]) and route["ledger_status"] == status, code + " source")
    check(row["source_file"] == "AUTHOR_RULINGS_2026-10-04_R%d.md" % (128 if code in {"L2", "L3", "L4"} else 127),
          code + " source ruling")
    source = (ROOT / row["source_file"]).read_text(encoding="utf8")
    start = source.index(row["author_verbatim"])
    check(source.count("\n", 0, start) + 1 == row["source_line"], code + " source quotation")
    loc = row["locator"]
    members = loc["locators"] if loc["type"] == "any_of" else [loc]
    labels = {v for m in members if m["type"] == "npz_label" and m["key"] == "labels" for v in m["values"]}
    check(route["label"] in labels, code + " source locator")
    legs = route["legs"]
    if code in EXEMPT:
        check(status == "exempt_riftlands" and not legs, code + " exempt")
        return "Preserve the Riftlands surface-outlet exemption for " + code + "."
    if code == "P2":
        check(status == "endorheic" and not legs, code + " closure")
        return "Verify P2 has no surface outlet and check inflow against evaporation under R117-9."
    check(route["corridor_status"] == "unresolved", code + " route coverage")
    if code in CHAINS:
        target = CHAINS[code]
        check(status == "chain" and basin["chain"][:2] == [code, target] and len(legs) == 1, code + " chain")
        target_id = int(basins[target]["basin_id"])
        check(legs[0]["receiver_basin"] == target and legs[0]["receiver_label"] == target_id and target_id in labels,
              code + " immediate basin")
        return f"Trace descending surface drainage from {code} into basin {target} before its water destination."
    if code == "L4":
        check(status == "split_two_outlets" and "internal valley divide" in basin["note"], code + " split")
        outlets = [item["terminal"] for item in basin["terminals"]]
    else:
        check(status == "chain" and basin["chain"] == [code], code + " direct route")
        outlets = [basin["terminal"]]
    observed = "|".join(leg["direction"] + " " + leg["receiver_kind"] for leg in legs)
    check(observed == DIRECT[code] and len(legs) == len(outlets), code + " ruled receivers")
    for leg, outlet in zip(legs, outlets):
        point = outlet["point"]
        y, x = point["native_y"], point["native_x"]
        check((leg["direction"], leg["receiver_kind"], leg["bind_method"], leg["ledger_point_yx"])
              == (outlet["compass"], outlet["kind"], outlet["bind_method"], [y, x]), code + " ledger terminal")
        check(any(m.get("yxyx") == [y, x, y + 1, x + 1] for m in members), code + " receiver locator")
        check(leg.get("partition_lake_id") == point.get("lake_id"), code + " receiving lake label")
    if code in {"P4", "L7"}:
        check(legs[0]["named_water_body"] == {"L7": "saral", "P4": "carrand"}[code], code + " named lake")
    specifics = {
        "L3": "Trace L3 west to its closest shore.",
        "L4": "Trace opposite sides of the L4 internal watershed by descent to the south sea and the west shore.",
        "L7": "Trace L7 northeast to its lake. The staged endpoint lies on Saral.",
        "P1": "Trace P1 east to its lake. The staged receiver is partition lake 4.",
        "P4": "Trace P4 north to Carrand.",
        "P7": "Trace P7 southeast into the bay. The ledger supplies a coastal point used as a bay proxy.",
        "P11": "Trace P11 northeast to its lake. The staged receiver is partition lake 2.",
    }
    return specifics.get(code, f"Trace descending surface drainage from {code} to the {observed} receiver.")


def generate(data_root):
    registry = read(REGISTRY)["obligations"]
    prior = {r["obligation_id"]: r for r in read(PRIOR)}
    levels = read(APPROVAL)["lakes"]
    ledger_path = data_root / LEDGER
    ledger_sha = digest(ledger_path)
    check(ledger_sha == "288b1928e82e15414092a2aef282f14fe431e1aa1082e559c8f33b593bc3800e", "Routing ledger identity")
    basins = {k: v for c in read(ledger_path)["continents"].values() if c["sheet"] == "lp" for k, v in c["basins"].items()}
    eligible = [r for r in registry if r["status"] == "CURRENT" and "lp" in r["sheets"] and r["carrier"] in UNCARRIED]
    entries, routes, lakes = [], {}, {}
    for row in sorted(eligible, key=lambda r: r["obligation_id"]):
        oid = row["obligation_id"]
        binding = row.get("ruling_test")
        entry = {k: row[k] for k in ("obligation_id", "place", "date", "carrier", "source_file", "source_line")}
        if oid in prior:
            stage = prior[oid]["step"]
            test = PARENT_TESTS.get(oid, prior[oid]["ruling_test"])
        elif oid in NEW_PLACES:
            stage, test = NEW_PLACES[oid]
        elif "routing" in row:
            stage, test = DRAIN, verify_route(row, basins)
            r = row["routing"]
            entry["routing"] = r
            check(r["basin"] not in routes, "Duplicate route " + r["basin"])
            routes[r["basin"]] = r
        elif binding and binding["kind"] == "water_level":
            body = binding["body_id"]
            check(body in levels and binding["level_m"] == levels[body]["design_surface_m"] and body not in lakes, oid)
            lakes[body] = binding["level_m"]
            stage, test = LAKE, f"Check the complete {body.title()} stage is level and within 3% of {lakes[body]} m."
        else:
            raise ValueError("Assign new current LP row " + oid)
        entry.update(has_locator=bool(row["locator"]), step=stage, proposed_output_test=test, registry_test=binding)
        entries.append(entry)
    ids = [e["obligation_id"] for e in entries]
    check(len(set(ids)) == len(ids) and set(ids) == {r["obligation_id"] for r in eligible}, "Incomplete carry-over")
    check(set(routes) == set(basins) == set(DIRECT) | set(CHAINS) | EXEMPT | {"P2"}, "Incomplete basin set")
    check(set(lakes) == set(levels), "Missing individual lake surface")
    route_count = sum(len(r["legs"]) for r in routes.values())
    check(route_count == 16 and sum(bool(r["legs"]) for r in routes.values()) == 15, "Route denominator")
    return dict(registry_sha256=digest(REGISTRY), prior_inventory_sha256=digest(PRIOR), routing_ledger_sha256=ledger_sha,
                uncarried_lp_rows=len(entries), prior_rows_retained=len(set(prior) & set(ids)),
                route_legs=route_count, closed_basin="P2", outlet_exempt_basins=sorted(EXEMPT, key=lambda s: int(s[1:])),
                design_levels_m=lakes, rows=entries)


def markdown(doc):
    stages = Counter(row["step"] for row in doc["rows"])
    lines = ["# LP carry-over inventory, 25 November 2026", "",
             f"The current registry has **{doc['uncarried_lp_rows']} LP rulings** whose terrain inputs remain outstanding. "
             f"The {doc['prior_rows_retained']} entries from the 24 November audit retain their stage assignments. "
             "The additions cover four geography controls, 21 individual basins and four individual water surfaces. "
             "[One record per ruling](CARRY_OVER_LP.json)", "", "| Proposed stage | Rows |", "|---|---:|"]
    lines += [f"| {s.replace(':', ',')} | {n} |" for s, n in sorted(stages.items())]
    lines += ["", "## Drainage and lake controls", "",
              "Fifteen basins have 16 directed legs. L2 first enters L3, which drains west to its closest shore. "
              "L6 first enters L7, which drains northeast to its lake. L4 has two separate outlets on opposite sides of its valley divide. "
              "P1 goes east into the lake and P4 north into Carrand. P2 stays closed. "
              "P3, P5, P8, P10 and P13 carry the Riftlands surface-outlet exemption. "
              "The October ledger supplies sources and receivers. The physical corridors and L4 divide require terrain evidence. "
              "P7 has a coastal proxy for the bay. [Routing sources and receiver readback](ROUTING_SOURCES.md)", "",
              "| Lake | Selected surface, m above planet mean sea level |", "|---|---:|"]
    lines += [f"| {body.title()} | {height} |" for body, height in sorted(doc["design_levels_m"].items())]
    lines += ["", "The individual lake rows specify level water over the complete named body, within the R23 allowance. "
              "The parent selection also governs the surrounding plain means and guide gradient. "
              "The inventory records proposed checks and any registry bindings. Terrain conformance requires a saved output assessment. "
              "[Approved elevation selection](../world_model/profiles/carrand_middle_elevation_approval_v1.json)", "",
              "## Reproduction", "",
              "From the linked worktree, this command compares both saved files byte for byte. Omit `--check` to regenerate them. "
              "[Generator](checks/carry_over_lp.py)", "",
              "```powershell",
              "& '../../../ChatGPT/world_model/.venv/Scripts/python.exe' -B 'ChatGPT/terrain_registry_review_20261125/checks/carry_over_lp.py' --data-root '../../..' --check",
              "```", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    doc = generate(options.data_root)
    for name, content in (("CARRY_OVER_LP.json", json.dumps(doc, indent=2, ensure_ascii=False) + "\n"),
                          ("CARRY_OVER_LP.md", markdown(doc))):
        path = HERE / name
        expected = content.encode("utf8")
        if options.check:
            check(path.read_bytes() == expected, "Stale " + name)
        else:
            path.write_bytes(expected)
    print(f"{doc['uncarried_lp_rows']} current uncarried rows, {doc['route_legs']} route legs, 1 closed, 5 exempt, 4 design levels.")
