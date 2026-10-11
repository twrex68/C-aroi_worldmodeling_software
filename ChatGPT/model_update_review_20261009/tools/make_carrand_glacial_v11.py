"""Opt-in repair of receiving-bed floors and admitted control domains."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[3];src=R/'v3_new_world/modeling/scripts/l3_glacial_v10.py';dst=R/'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_glacial_v11_carrand.py'
s=src.read_bytes().decode('utf-8')
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
change('    a = ap.parse_args()','    ap.add_argument("--receiving-bed-contract", action="store_true", help="Preserve receiving-datum submerged floors and admitted control domains; off retains v10.")\n    a = ap.parse_args()')
change('    floor_ctrl = None','    receiving_px = np.zeros((H, W), bool)\n    receiving_affected = np.zeros((H, W), bool)\n    receiving_only = None\n    sculpt_ctrl = sculpt.copy()\n    floor_ctrl = None')
change('            np.add.at(floor_sum, (iy_, ix_), floor_final)','            if datum_mode == "receiving":\n                receiving_px[iy_, ix_] = True\n            np.add.at(floor_sum, (iy_, ix_), floor_final)')
change('        floor_ctrl = np.where(ctrl_trunk & (floor_ctrl < 1.0), np.minimum(zD, 1.0), floor_ctrl)', '        floor_ctrl = np.where(ctrl_trunk & (floor_ctrl < 1.0) & ~(receiving_px & bool(a.receiving_bed_contract)), np.minimum(zD, 1.0), floor_ctrl)')
change('    def _v7_profile(trunk_, floor_, wkm_field_):','    def _v7_profile(trunk_, floor_, wkm_field_, domain_=None):')
change('        z_ = zD.copy()','        profile_domain = sculpt if domain_ is None else domain_\n        z_ = zD.copy()')
change('            near_p = sculpt & (dist_p < wn_p)','            near_p = profile_domain & (dist_p < wn_p)')
change('        z_ctrl_only = _v7_profile(ctrl_trunk, floor_ctrl, ctrl_wkm_full)','        z_ctrl_only = _v7_profile(ctrl_trunk, floor_ctrl, ctrl_wkm_full, sculpt_ctrl if a.receiving_bed_contract else None)\n        if a.receiving_bed_contract:\n            receiving_only = _v7_profile(ctrl_trunk & receiving_px, floor_ctrl, ctrl_wkm_full, sculpt_ctrl)\n            receiving_affected = (receiving_only < zD) & sculpt_ctrl')
change('    z[~sculpt] = zD[~sculpt]','    output_domain = (sculpt | sculpt_ctrl) if a.receiving_bed_contract else sculpt\n    if a.receiving_bed_contract and receiving_only is not None:\n        z[receiving_affected] = np.minimum(z[receiving_affected], receiving_only[receiving_affected])\n    z[~output_domain] = zD[~output_domain]')
change('outside_domain_bit_exact=bool(np.array_equal(z32[~sculpt], zD.astype(np.float32)[~sculpt]))','outside_domain_bit_exact=bool(np.array_equal(z32[~output_domain], zD.astype(np.float32)[~output_domain]))')
change('    bpx = max(4, int(round(64.0 / step)))','    if a.receiving_bed_contract:\n        unruled = touched & ~receiving_affected\n        g["land_above_sea"] = bool((z32[unruled] >= np.minimum(zD.astype(np.float32)[unruled], 1.0) - 1e-3).all())\n        g["receiving_profile_not_filled"] = bool((z32[receiving_affected] <= receiving_only[receiving_affected].astype(np.float32) + 1e-3).all()) if receiving_only is not None else True\n    bpx = max(4, int(round(64.0 / step)))')
# Copies live outside scripts; preserve import/project discovery explicitly.
needle='from pathlib import Path';change(needle,needle+'\nimport sys as _carrand_sys\n_carrand_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "v3_new_world/modeling/scripts"))')
ast.parse(s)
# The datum variable must be bound by the inherited loop before the insertion.
assert 'datum_mode =' in s
with dst.open('x',encoding='utf-8',newline='') as f:f.write(s)
print(json.dumps(dict(candidate=dst.relative_to(R).as_posix(),source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),sha256=hashlib.sha256(dst.read_bytes()).hexdigest())))
