import csv, json, os, sys

RF = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1"

slugs = ["ela_tarem","lp","arisca_ulthwain","alturasia","kal_torith","karas_guran",
         "kethara","kal_ushar","maris","sironia","polnaria","farhold_group"]

rows_out = []

for slug in slugs:
    d = os.path.join(RF, f"basin_inventory2_20261004_w1_{slug}")
    summ_path = os.path.join(d, "summary.json")
    csv_path = os.path.join(d, "basin_inventory.csv")
    lake_path = os.path.join(d, f"{slug}_lake_inventory.csv")

    with open(summ_path, encoding="utf-8") as f:
        summ = json.load(f)

    seconds = summ.get("seconds")
    ge1000_n = summ.get("ge_1000km2", {}).get("n")

    # read basin csv
    with open(csv_path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        rows = list(r)

    me_ge1000 = [row for row in rows if float(row["area_km2"]) >= 1000.0 and row.get("kind_v2") == "mountain_enclosed"]
    me_count = len(me_ge1000)
    me_area_total = sum(float(row["area_km2"]) for row in me_ge1000)

    sea_end = 0
    nonterm_end = 0
    nonterm_examples = []
    for row in me_ge1000:
        chain = row.get("spill_chain", "")
        if chain.endswith("->sea") or chain == "sea":
            sea_end += 1
        else:
            nonterm_end += 1
            nonterm_examples.append((row["id"], chain))

    # lakes
    with open(lake_path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        lake_rows = list(r)
    n_lakes = len(lake_rows)
    outlet_false = [row for row in lake_rows if row.get("outlet_found") in ("False", "0", "", "FALSE")]
    # be careful: outlet_found column stringly "True"/"False"
    outlet_false = [row for row in lake_rows if str(row.get("outlet_found")).strip().lower() == "false"]
    n_outlet_false = len(outlet_false)
    worst_gap = max((float(row["spill_depth_m"]) for row in outlet_false), default=None)

    rows_out.append({
        "slug": slug,
        "seconds": seconds,
        "ge1000_n": ge1000_n,
        "me_count": me_count,
        "me_area_total": round(me_area_total, 1),
        "sea_end": sea_end,
        "nonterm_end": nonterm_end,
        "nonterm_examples": nonterm_examples[:5],
        "n_lakes": n_lakes,
        "n_outlet_false": n_outlet_false,
        "worst_gap": worst_gap,
    })

for row in rows_out:
    print(row)
