"""Opt-in source-mask carry and receiving-only glacial admission; originals held."""
import ast
from pathlib import Path
R = Path(__file__).resolve().parents[3]
C = R / 'ChatGPT/model_update_review_20261009/terrain_candidates_v2'


def replace(source, old, new):
    assert source.count(old) == 1, (old, source.count(old))
    return source.replace(old, new)


s = (C / 'l3_uplift_field_v26_carrand.py').read_bytes().decode('utf-8')
s = replace(s, 'import carrand_source_support_v2 as CARRAND', 'import carrand_source_support_v2 as CARRAND\nimport carrand_receiving_seals_v1 as RECEIVING_SEALS')
s = replace(s, '    a = ap.parse_args()', '    ap.add_argument("--carrand-receiving-seals", default=None, help="Verified receiving-only mask; original protection remains unchanged.")\n    a = ap.parse_args()')
s = replace(s, '    np.savez_compressed(out / f"{slug}_uplift_field.npz", **carrand_fields)',
            '    receiving_seal_report = None\n    if a.carrand_receiving_seals:\n        carrand_fields, receiving_seal_report = RECEIVING_SEALS.attach_source(carrand_fields, cls, aux["protect"], lake_id, (0, 0), a.carrand_receiving_seals)\n    np.savez_compressed(out / f"{slug}_uplift_field.npz", **carrand_fields)')
s = replace(s, '    if carrand_report: rep["carrand_source_support"] = carrand_report',
            '    if carrand_report: rep["carrand_source_support"] = carrand_report\n    if receiving_seal_report: rep["carrand_receiving_seals"] = receiving_seal_report')
ast.parse(s)
with (C / 'l3_uplift_field_v27_carrand.py').open('x', encoding='utf-8', newline='') as f:
    f.write(s)

s = (C / 'l3_glacial_v12_carrand.py').read_bytes().decode('utf-8')
s = replace(s, 'import numpy as np', '_carrand_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))\nimport carrand_receiving_seals_v1 as RECEIVING_SEALS\n\nimport numpy as np')
s = replace(s, '    a = ap.parse_args()', '    ap.add_argument("--receiving-seal-contract", default=None, help="Exact opt-in receiving-only migration; requires matching source fields and control pack.")\n    a = ap.parse_args()\n    if a.receiving_seal_contract and (not a.receiving_bed_contract or a.control_width_convention != "full_width" or not a.control):\n        raise SystemExit("REFUSED: seal migration requires receiving beds, full widths and exact control pack")')
s = replace(s, '    sculpt &= ~lone_top',
            '    sculpt &= ~lone_top\n    seal_release, seal_contract = RECEIVING_SEALS.from_fields(F, sw, cls, prot, lone_top, (y0w, x0w), a.receiving_seal_contract, a.control)')
s = replace(s, '        sculpt_ctrl = sculpt | (ctrl_extra_domain & ~prot & ~lone_top)',
            '        sculpt_ctrl = (RECEIVING_SEALS.admitted_domain(sculpt, ctrl_extra_domain, prot, lone_top, seal_release, ctrl_trunk, receiving_px)\n                       if a.receiving_seal_contract else sculpt | (ctrl_extra_domain & ~prot & ~lone_top))')
s = replace(s, '        z[receiving_affected] = np.minimum(z[receiving_affected], receiving_only[receiving_affected])',
            '        z[receiving_affected] = np.minimum(z[receiving_affected], receiving_only[receiving_affected])\n        z[seal_release] = receiving_only[seal_release]')
s = replace(s, 'protection_bit_exact=bool(np.array_equal(z32[prot], zD.astype(np.float32)[prot]))',
            'protection_bit_exact=bool(np.array_equal(z32[prot & ~seal_release], zD.astype(np.float32)[prot & ~seal_release]))')
s = replace(s, '    bpx = max(4, int(round(64.0 / step)))',
            '    if a.receiving_seal_contract:\n        g["receiving_seal_cells_carved"] = bool(receiving_affected[seal_release].all())\n        g["receiving_seal_only_receiving_cut"] = bool(receiving_only is not None and np.array_equal(z32[seal_release], receiving_only[seal_release].astype(np.float32)))\n    bpx = max(4, int(round(64.0 / step)))')
# Geometry-changing width/depth tuning cannot reuse a mask certified at unity.
s = replace(s, '        ctrl_feat_id = np.zeros((H, W), np.uint8)',
            '        if a.receiving_seal_contract and (wmax_frac != 1.0 or dmax_frac != 1.0):\n            raise SystemExit("REFUSED: seal migration controls require unchanged physical widths/depths")\n        ctrl_feat_id = np.zeros((H, W), np.uint8)')
ast.parse(s)
with (C / 'l3_glacial_v13_carrand.py').open('x', encoding='utf-8', newline='') as f:
    f.write(s)
print('Prepared opt-in C27 mask carry and glacial v13 receiving-only admission')
