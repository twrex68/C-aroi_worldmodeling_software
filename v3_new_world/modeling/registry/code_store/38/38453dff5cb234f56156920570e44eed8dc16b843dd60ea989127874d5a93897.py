"""Ingest the author's filled island gazetteer (R41; ADQ-6/7 round 1).

The author's CSV (AUTHOR_ISLAND_GAZETTEER_v2.csv) comes back with:
  Name            per-island names (73 this round; more later)
  Chain           the geometric CH numbers (author-confirmed/adjusted)
  Chain name      the AUTHORED organizing unit - named archipelagos that
                  can span several geometric chains (e.g. all of
                  Alturasia's scatter = 'Kyvan' except the named
                  Barriers)
  Special Geology volcanic inventories + terrain characters (ADQ-7 feed)

This script: preserves the CSV verbatim as a declared input (hashed copy
in rf1), merges it with the frozen ledger by ID into
`island_gazetteer_authored_v1.json` (per-island records + named-group
rollups + the volcanic register for the L2 stage-A reconciliation), and
reports any Chain assignments that differ from the geometric ledger (the
author's value WINS; differences recorded, never silently merged).
Unnamed chains/islands stay open by the author's word - later rounds
append.
"""
import csv
import hashlib
import json
import shutil
from collections import defaultdict
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
CSV_IN = PROJECT / "AUTHOR_ISLAND_GAZETTEER_v2.csv"
CSV_KEEP = RF / "island_gazetteer_author_round1_20260921.csv"
LEDGER = RF / "island_ledger_20260920_v1.json"
OUT = RF / "island_gazetteer_authored_v1.json"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    rows = list(csv.DictReader(open(CSV_IN, encoding="utf-8-sig")))
    shutil.copy(CSV_IN, CSV_KEEP)
    led = json.loads(LEDGER.read_text(encoding="utf-8"))
    led_isl = {}
    for slug, sheet in led["sheets"].items():
        for i in sheet["islands"]:
            led_isl[i["id"]] = (slug, i)
    world_ids = {w["id"] for w in led["world_only"]}

    islands = []
    groups = defaultdict(lambda: dict(islands=[], continents=set(),
                                      total_sqmi=0, volcanic=[]))
    volcanic_register = []
    chain_diffs = []
    n_named = n_geo = 0
    for r in rows:
        iid = r["ID"].strip()
        name = r["Name"].strip() or None
        chain = r["Chain"].strip() or None
        gname = r.get("Chain name", "").strip() or None
        geo = r["Special Geology"].strip() or None
        rec = dict(id=iid, name=name, chain=chain, group=gname,
                   special_geology=geo,
                   rough_sqmi=r.get("Rough Size (sq mi)"),
                   continent=r["Continent"])
        if iid in led_isl:
            slug, li = led_isl[iid]
            rec["ledger"] = dict(chain_geometric=li["chain_id"],
                                 n_px=li["n_px"], lat=li["lat"],
                                 lon=li["lon"], geom_id=li["geom_id"])
            geo_ch = li["chain_id"].split("-", 1)[-1]
            if chain and chain != geo_ch:
                chain_diffs.append(dict(id=iid, author=chain,
                                        geometric=geo_ch))
        elif iid not in world_ids:
            chain_diffs.append(dict(id=iid, author=chain,
                                    geometric="NOT IN LEDGER"))
        islands.append(rec)
        if name:
            n_named += 1
        if geo:
            n_geo += 1
            if "volcan" in geo.lower() or "hotspot" in geo.lower():
                volcanic_register.append(dict(
                    id=iid, name=name, group=gname, geology=geo,
                    lat=rec.get("ledger", {}).get("lat"),
                    lon=rec.get("ledger", {}).get("lon")))
        if gname:
            g = groups[gname]
            g["islands"].append(iid)
            g["continents"].add(iid.split("-ISL")[0].split("-")[0]
                                if iid.startswith("W-") else
                                iid.split("-ISL")[0])
            try:
                g["total_sqmi"] += float(r.get("Rough Size (sq mi)") or 0)
            except ValueError:
                pass
            if geo and ("volcan" in geo.lower()
                        or "hotspot" in geo.lower()):
                g["volcanic"].append(iid)
    group_rows = {k: dict(n_islands=len(v["islands"]),
                          continents=sorted(v["continents"]),
                          total_sqmi=round(v["total_sqmi"]),
                          volcanic_islands=v["volcanic"],
                          islands=v["islands"])
                  for k, v in sorted(groups.items())}
    doc = dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority=("R41 (author round 1, 2026-09-21): names/groups/"
                   "geology are AUTHORED DATA; the author's Chain wins "
                   "over the geometric ledger where they differ; unnamed "
                   "chains and islands stay open for later rounds "
                   "(author's word)"),
        provenance=dict(csv=str(CSV_KEEP.relative_to(PROJECT)),
                        csv_sha256=sha256(CSV_KEEP),
                        ledger_sha256=sha256(LEDGER)),
        counts=dict(rows=len(rows), named_islands=n_named,
                    named_groups=len(group_rows),
                    special_geology=n_geo,
                    volcanic_register=len(volcanic_register),
                    chain_diffs=len(chain_diffs)),
        named_groups=group_rows,
        volcanic_register=volcanic_register,
        chain_diffs_author_wins=chain_diffs,
        islands=islands)
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(f"INGEST_OK: {len(rows)} rows; {n_named} named islands; "
          f"{len(group_rows)} named groups; {len(volcanic_register)} "
          f"volcanic register entries; {len(chain_diffs)} chain diffs "
          "(author wins)")
    for g, v in group_rows.items():
        print(f"  {g}: {v['n_islands']} isl on {'/'.join(v['continents'])}"
              f", ~{v['total_sqmi']:,} sq mi"
              + (f", volcanic x{len(v['volcanic_islands'])}"
                 if v['volcanic_islands'] else ""))


if __name__ == "__main__":
    main()
