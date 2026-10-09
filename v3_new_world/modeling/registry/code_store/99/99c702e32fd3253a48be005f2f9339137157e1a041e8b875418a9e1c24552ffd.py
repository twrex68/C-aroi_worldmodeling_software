"""Patcher (S12): l3_uplift_field_v2 -> v3 (R90-3/5): --ranges (a promoted ranges dir; default ranges_20260918_v3),
--extra (promotion.json files: envelope, ruled type/front, geometry of the promoted ranges), --fjord-zone (an npz with
zone + intensity at q-subsampling; lone/hill stamps inside the zone take the fjord family, and the intensity is stored
for Stage E)."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "l3_uplift_field_v2.py").read_text(encoding="utf-8")
p = p.replace('"""\nl3_uplift_field_v2.py --', '"""\nl3_uplift_field_v3.py -- v2 + promoted ranges (--ranges, --extra promotion.json) and the Kethara-type fjord\n'
              'zone (--fjord-zone: lone/hill stamps in the zone take the fjord family; intensity stored as fjord_intensity).\n\nl3_uplift_field_v2.py --', 1)
a1 = '    ap.add_argument("--out", required=True)\n'
assert p.count(a1) == 1
p = p.replace(a1, a1 + '    ap.add_argument("--ranges", default=None)\n    ap.add_argument("--extra", nargs="*", default=[])\n'
              '    ap.add_argument("--fjord-zone", default=None)\n', 1)
o1 = '    owner = np.load(RF / f"ranges_20260918_v3/{slug}_ranges.npz")["owner"]\n'
assert p.count(o1) == 1
p = p.replace(o1, '    rdir = Path(a.ranges) if a.ranges else RF / "ranges_20260918_v3"\n    owner = np.load(rdir / f"{slug}_ranges.npz")["owner"]\n'
              '    extra = []\n    for e_ in a.extra:\n        extra += json.loads(Path(e_).read_text(encoding="utf-8"))["ranges"]\n', 1)
o2 = '    rng_c, lone_c, hill_c = cls == 4, cls == 5, cls == 6\n'
assert p.count(o2) == 1
p = p.replace(o2, '    for r_ in extra:\n        ruled[r_["range_id"]] = dict(range_id=r_["range_id"], atlas_id=f"{slug}-R{r_[\'range_id\']:02d}", type=r_["type"],\n'
              '                                     family_code=r_["family_code"], front_bearing_deg=r_["front_bearing_deg"], provisional=False)\n'
              '        geo[r_["range_id"]] = dict(axis_bearing_deg=r_["axis_bearing_deg"])\n' + o2, 1)
o3 = '    for rid_s, e in v13rep.get("envelopes", {}).items():\n        ceiling[(owner == int(rid_s)) & rng_c] = np.float32(e)\n'
assert p.count(o3) == 1
p = p.replace(o3, o3 + '    for r_ in extra:\n        ceiling[(owner == r_["range_id"]) & rng_c] = np.float32(r_["envelope_m"])\n', 1)
o4 = '    glacial = blocks_to_px(dl["glacial"].astype(np.uint8), H, W).astype(bool)\n'
assert p.count(o4) == 1
p = p.replace(o4, o4 + '    fjord_int = np.zeros((H, W), np.float32)\n    if a.fjord_zone:\n        fz = np.load(a.fjord_zone); q_ = int(fz["q"])\n'
              '        zq = np.kron(fz["zone"].astype(np.uint8), np.ones((q_, q_), np.uint8))[:H, :W].astype(bool)\n'
              '        iq = np.kron(fz["intensity"].astype(np.float32), np.ones((q_, q_), np.float32))[:H, :W]\n'
              '        zq = np.pad(zq, ((0, H - zq.shape[0]), (0, W - zq.shape[1]))); iq = np.pad(iq, ((0, H - iq.shape[0]), (0, W - iq.shape[1])))\n'
              '        family[(lone_c | hill_c) & zq] = 8\n        fjord_int = np.where(zq, iq, 0).astype(np.float32)\n', 1)
o5 = "protect=protect, outlets=outlets, glacial=glacial, acc_crit_km2=acc, d_mult=dm)"
assert p.count(o5) == 1
p = p.replace(o5, "protect=protect, outlets=outlets, glacial=glacial, acc_crit_km2=acc, d_mult=dm, fjord_intensity=fjord_int)", 1)
p = p.replace("inputs=dict(partition=part.name, ruled=Path(a.ruled).name, atlas=Path(a.atlas).name, v13=h13.name),",
              "inputs=dict(partition=part.name, ruled=Path(a.ruled).name, atlas=Path(a.atlas).name, v13=h13.name, ranges=rdir.name, extra=[str(e) for e in a.extra], fjord_zone=a.fjord_zone),", 1)
(S / "l3_uplift_field_v3.py").write_text(p, encoding="utf-8"); print("v3 written")
