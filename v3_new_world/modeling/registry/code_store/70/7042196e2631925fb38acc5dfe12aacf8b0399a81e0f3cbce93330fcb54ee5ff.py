#!/usr/bin/env python3
"""make_world_island_field_v3.py -- l3_world_island_field_v3 = v2 + R112-3's erodibility for the radial canyon islands
(Agent K, 2026-10-01; Stage H). For an island whose spec entry carries `radial_v3` (layout v3's curved, ranked, converging
courses), the erodibility stops drawing the courses as straight weak bands; every other island, and every island on a spec
without `radial_v3`, is v2's bit for bit.
    python make_world_island_field_v3.py --src scripts/l3_world_island_field_v2.py --out scripts/l3_world_island_field_v3.py [--check]
The swept-circle look of v1/v2's old shields, measured (k66 on the R111 final surface): W-ISL-02's junction angles p50 64 deg
with 39% >= 75 deg (comb-like right-angle tributaries; Kauai 41 deg / 22%, Reunion 45 deg / 19%). Its cause: straight radial
bands of weak rock (canyon country k 1.8, x1.5 within 3 km of each course) between resistant planeze (k 0.5, channel heads
only at 24 km2), so tributaries on the planeze stay short and enter the canyon square-on. v3, per `radial_v3.field`:
  * the planeze / canyon-country contrast lowered (k22, k23) and the planeze's channel-initiation area (acc22) cut, so the
    interfluves grow real tributaries;
  * the course weakness a smooth decay, k x (1 + a exp(-d / s)) -- dominant courses (lines bit 1) and minor (bit 2) each
    with its own (a, s) -- instead of v1's hard x1.5 band;
  * a STRUCTURAL anisotropic erodibility, k x exp(amp n), n a value noise stretched `stretch` x along the island's trend
    (layout v3's trend_deg), so joints / grabens steer valleys without drawing lines.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageH_patchcore_v1 as PC  # noqa: E402

HEAD_OLD = '"""l3_world_island_field_v2.py (Agent K, 2026-10-01; R111 + the seam-unit fix; PROPOSED)'
HEAD_NEW = ('"""l3_world_island_field_v3.py (Agent K, 2026-10-01; R112-3; PROPOSED) -- v2 + the radial canyon islands\' erodibility\n'
            '(spec `radial_v3.field`): a lower planeze / canyon contrast, a smooth course weakness instead of a hard band, and a\n'
            'structural anisotropic noise along the island\'s trend. Islands without `radial_v3` == v2 bit for bit.\n'
            '    python l3_world_island_field_v3.py --part <partition dir> --spec <stageH_layout_spec_v3.json> --out <field dir>\n'
            '\n'
            'l3_world_island_field_v2.py (Agent K, 2026-10-01; R111 + the seam-unit fix; PROPOSED)')
REPL = [
    ('        kb[m] = kz; acc[m] = az\n',
     '        kb[m] = kz; acc[m] = az\n'
     '    # v3 (R112-3): the radial canyon islands\' planeze / canyon contrast and the planeze\'s channel heads\n'
     '    rv3 = {int(sp_["id"]): sp_["radial_v3"] for sp_ in spec["islands"].values() if sp_.get("radial_v3")}\n'
     '    v3m = np.isin(isl, list(rv3)) if rv3 else np.zeros((H, W), bool)\n'
     '    for iid_, rc_ in rv3.items():\n'
     '        fz_ = rc_["field"]\n'
     '        mi_ = isl == iid_\n'
     '        kb[mi_ & (zone == 22)] = fz_["k22"]; kb[mi_ & (zone == 23)] = fz_["k23"]\n'
     '        acc[mi_ & (zone == 22)] = fz_["acc22"]; acc[mi_ & (zone == 23)] = fz_["acc23"]\n'),
    ('    kb = np.where((c1 | c2) & np.isin(zone, (22, 23)), kb * 1.5, kb)\n',
     '    kb = np.where((c1 | c2) & np.isin(zone, (22, 23)) & ~v3m, kb * 1.5, kb)\n'
     '    v3rep = {}\n'
     '    if rv3:                                       # v3: a smooth course weakness + a structural anisotropic erodibility\n'
     '        _, d1v = near(1, 0.0); _, d2v = near(2, 0.0)\n'
     '        for iid_, rc_ in rv3.items():\n'
     '            fz_ = rc_["field"]\n'
     '            mi_ = (isl == iid_) & np.isin(zone, (22, 23))\n'
     '            (a1_, s1_), (a2_, s2_) = fz_["weak_dom"], fz_["weak_minor"]\n'
     '            kb = np.where(mi_, kb * (1.0 + a1_ * np.exp(-d1v / s1_)) * (1.0 + a2_ * np.exp(-d2v / s2_)), kb)\n'
     '            an_ = fz_["aniso"]\n'
     '            ys_, xs_ = np.nonzero(isl == iid_)\n'
     '            ya_, yb_, xa_, xb_ = ys_.min(), ys_.max() + 1, xs_.min(), xs_.max() + 1\n'
     '            Lq = int(1.5 * max(yb_ - ya_, xb_ - xa_)) + 8\n'
     '            base_ = NZ.value_noise((Lq, Lq), an_["scale_km"] / dyk, a.slug, "world_island_field_v3", "aniso", int(iid_), octaves=2)\n'
     '            base_ = (base_ - base_.mean()) / max(float(base_.std()), 1e-9)\n'
     '            th_ = np.radians(rc_["trend_deg"])\n'
     '            Yq, Xq = np.mgrid[ya_:yb_, xa_:xb_]\n'
     '            cyq, cxq = 0.5 * (ya_ + yb_), 0.5 * (xa_ + xb_)\n'
     '            uu = -(Yq - cyq) * np.cos(th_) + (Xq - cxq) * np.sin(th_)       # along the trend (km ~ cells)\n'
     '            vv = (Yq - cyq) * np.sin(th_) + (Xq - cxq) * np.cos(th_)        # across\n'
     '            nq = ndimage.map_coordinates(base_, [vv + Lq / 2.0, uu / an_["stretch"] + Lq / 2.0], order=1, mode="reflect")\n'
     '            sub_ = kv[ya_:yb_, xa_:xb_]\n'
     '            mloc = isl[ya_:yb_, xa_:xb_] == iid_\n'
     '            sub_[mloc] = sub_[mloc] * np.exp(an_["amp"] * np.clip(nq[mloc], -2.5, 2.5))\n'
     '            v3rep[str(iid_)] = dict(k22=fz_["k22"], k23=fz_["k23"], acc22=fz_["acc22"], acc23=fz_["acc23"], weak_dom=fz_["weak_dom"], weak_minor=fz_["weak_minor"],\n'
     '                                    aniso=an_, trend_deg=rc_["trend_deg"])\n'),
    ('               islands=isl_rep, counts=dict(domain_px=int(dom.sum()), land_px=int(land.sum()), protect_land_px=int((protect & land).sum()),\n',
     '               radial_v3=v3rep or None,                                                   # v3\n'
     '               islands=isl_rep, counts=dict(domain_px=int(dom.sum()), land_px=int(land.sum()), protect_land_px=int((protect & land).sum()),\n'),
    ('    d.text((6, 6), f"l3_world_island_field_v2 {a.slug}: the type-4 encoding (1/{f})", fill=(10, 10, 10))\n',
     '    d.text((6, 6), f"l3_world_island_field_v3 {a.slug}: the type-4 encoding (1/{f})", fill=(10, 10, 10))\n'),
]

if __name__ == "__main__":
    PC.run(REPL, HEAD_OLD, HEAD_NEW, src_must_start='#!/usr/bin/env python3\n"""l3_world_island_field_v2.py', forbid=('"l3_world_island_field_v2 {a.slug}',))
