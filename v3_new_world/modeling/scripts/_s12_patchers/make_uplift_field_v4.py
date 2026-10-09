"""Patcher (S12): l3_uplift_field_v3 -> v4. (1) The polar flattening rules on the range CEILINGS: v13 multiplied every
height by the per-pixel latitude taper (R8: 15% at 84.9N -> 0 at 55N; R15-4: 15% at 75S -> 0 at 60S) and Polnaria by a
uniform 0.80 (R6-1), so the record heights carry it but the v13 envelopes do not; v4 multiplies each range ceiling by the
same factor (lone and hill ceilings come from the record heights, already tapered). (2) Promoted-range atlas ids use the
sheet TAG (ET-R06, not ela_tarem-R06)."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "l3_uplift_field_v3.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_uplift_field_v3.py --', '"""\nl3_uplift_field_v4.py -- v3 with the polar flattening (R8, R15-4, R6-1) applied to the range ceilings, and\nsheet-tag atlas ids for promoted ranges.\n\nl3_uplift_field_v3.py --', 1)
old = '    for r_ in extra:\n        ceiling[(owner == r_["range_id"]) & rng_c] = np.float32(r_["envelope_m"])\n'
assert p.count(old) == 1
new = old + ('    # polar flattening on the range ceilings (as v13 applied it to every height)\n'
             '    if slug == "polnaria":\n'
             '        taper = np.float32(0.80)\n'
             '        ceiling[rng_c] *= taper\n'
             '    else:\n'
             '        yy_, xx_ = np.nonzero(rng_c)\n'
             '        la_, _ = SG.sheet_geom(slug).latlon(yy_.astype(np.float64), xx_.astype(np.float64))\n'
             '        tp_ = (1.0 - 0.15 * np.clip((la_ - 55.0) / (84.9 - 55.0), 0, 1) - 0.15 * np.clip((-la_ - 60.0) / (75.0 - 60.0), 0, 1))\n'
             '        ceiling[yy_, xx_] = (ceiling[yy_, xx_] * tp_).astype(np.float32)\n')
p = p.replace(old, new, 1)
TAG = '{"lp": "LP", "ela_tarem": "ET", "alturasia": "AL", "arisca_ulthwain": "AU", "kal_torith": "KT", "kal_ushar": "KU", "karas_guran": "KG", "kethara": "KE", "maris": "MA", "polnaria": "PO", "sironia": "SI"}'
o2 = 'atlas_id=f"{slug}-R{r_[\'range_id\']:02d}"'
assert p.count(o2) == 1
p = p.replace(o2, 'atlas_id=f"{SHEET_TAG[slug]}-R{r_[\'range_id\']:02d}"', 1)
assert p.count("SEED = 20260918\n") == 1
p = p.replace("SEED = 20260918\n", "SEED = 20260918\nSHEET_TAG = " + TAG + "\n", 1)
(S / "l3_uplift_field_v4.py").write_text(p, encoding="utf-8"); print("v4 written")
