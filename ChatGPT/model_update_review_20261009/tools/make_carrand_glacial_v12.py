"""Explicit physical full-width convention for current receiving controls."""
from pathlib import Path
import ast,hashlib,json
R=Path(__file__).resolve().parents[3];C=R/'ChatGPT/model_update_review_20261009/terrain_candidates_v2';src=C/'l3_glacial_v11_carrand.py';dst=C/'l3_glacial_v12_carrand.py';s=src.read_bytes().decode('utf-8')
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
change('    a = ap.parse_args()','    ap.add_argument("--control-width-convention", choices=("legacy_radius", "full_width"), default="legacy_radius", help="Current physical widths require full_width; legacy_radius preserves older control interpretation.")\n    a = ap.parse_args()')
change('            w_dense = np.interp(cf, st_frac[order], st_w[order]) * wmax_frac','            w_dense = np.interp(cf, st_frac[order], st_w[order]) * wmax_frac\n            if a.control_width_convention == "full_width":\n                w_dense = w_dense * 0.5')
change('        if datum_summary:', '        if a.control_width_convention != "legacy_radius":\n            v7ctrl["control_width_convention"] = a.control_width_convention\n            v7ctrl["profile_radius_fraction_of_station_width"] = 0.5\n        if datum_summary:')
ast.parse(s)
with dst.open('x',encoding='utf-8',newline='') as f:f.write(s)
print(json.dumps(dict(candidate=dst.relative_to(R).as_posix(),sha256=hashlib.sha256(dst.read_bytes()).hexdigest())))
