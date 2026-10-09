import json, sys
for tag in sys.argv[1:]:
    row = [tag]
    for s in ("sironia", "ela_tarem", "lp", "kethara"):
        r = json.load(open(f"runs_v3/{s}_{tag}/seam_grade_report.json"))
        ip = r["per_class"]["island plateau"]["extreme_share_after"]
        fj = r["per_class"].get("fjord upland", {}).get("extreme_share_after")
        cov = [i["cover_change"] for i in r["island_plateau_cover"]["islands"] if i.get("cells_changed_on_island", 0) > 0]
        pl = r["ramp_placement"]
        g = [k for k, v in r["gates"].items() if v is False]
        row.append(f"{s}: ip {ip} fj {fj} cover min {min(cov):.3f} mean {sum(cov)/len(cov):.4f} river_km {pl['km_shifted_river']} inplace {pl['km_in_place']} false {g}")
    print("\n   ".join(row))
