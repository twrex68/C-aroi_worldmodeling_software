"""Patcher (S12): plates_lem_sweep_v2 -> v3 (R88/ADQ-89 criterion). The pass test is RELIEF-RELATIVE: each band RMS
and the 30-km hull deficit divided by the window's median 30-km relief (both sides measured with the Earth-identical
relief-core instrument); bands within +-25% of Earth's ratio, hull within +-30%. Crest heights are authored
(envelopes), so absolute relief is not a target. D rows configurable; absolute parity ratios kept in the table."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "plates_lem_sweep_v2.py").read_text(encoding="utf-8")
p = p.replace('"""\nplates_lem_sweep_v2.py --', '"""\nplates_lem_sweep_v3.py -- v2 with the RELIEF-RELATIVE criterion (band / median 30-km relief and hull / relief\n'
              'against Earth\'s same ratios) and configurable D rows (--ds).\n\nplates_lem_sweep_v2.py --', 1)
p = p.replace('    ap.add_argument("--tag", required=True)\n', '    ap.add_argument("--tag", required=True)\n    ap.add_argument("--ds", nargs="+", type=float, default=list(DS))\n', 1)
p = p.replace("        for D in DS:\n            for acc in ACCS:\n                g = RF", "        for D in a.ds:\n            for acc in ACCS:\n                g = RF", 1)
p = p.replace("        for i, D in enumerate(DS):", "        for i, D in enumerate(a.ds):", 1)
p = p.replace("(len(DS) + 1) * (C + 30)", "(len(a.ds) + 1) * (C + 30)", 1)
old = """                ratios["hull_deficit_30km"] = round(pm["hull_deficit_30km_m"] / anc["hull_deficit_30km_m"], 2)"""
new = """                ratios["hull_deficit_30km"] = round(pm["hull_deficit_30km_m"] / anc["hull_deficit_30km_m"], 2)
                abs_ratios = dict(ratios)
                rel_o = pm["local_relief_30km_m"]["median"]; rel_e = anc["local_relief_30km_m"]["median"]
                rr = rel_o / rel_e
                ratios = {k: round(v / rr, 2) for k, v in abs_ratios.items()}      # relief-relative (R88 criterion)
                ratios["relief30_ratio"] = round(rr, 2)"""
assert p.count(old) == 1; p = p.replace(old, new, 1)
p = p.replace("band_ok = all(v is not None and abs(v - 1) <= 0.25 for k, v in ratios.items() if k != \"hull_deficit_30km\")",
              "band_ok = all(v is not None and abs(v - 1) <= 0.25 for k, v in ratios.items() if k not in (\"hull_deficit_30km\", \"relief30_ratio\"))", 1)
p = p.replace("ratios=ratios, driver_ratios=driver_ratios,", "ratios=ratios, abs_ratios=abs_ratios, driver_ratios=driver_ratios,", 1)
p = p.replace("[np.log(v) ** 2 for v in ratios.values() if v]", "[np.log(v) ** 2 for k, v in ratios.items() if v and k != \"relief30_ratio\"]", 1)
p = p.replace("PASS (Earth-identical relief-core instrument) = every band", "PASS (Earth-identical relief-core instrument, RELATIVE to the median 30-km relief) = every band", 1)
(S / "plates_lem_sweep_v3.py").write_text(p, encoding="utf-8"); print("v3 written")
