#!/usr/bin/env python3
"""l3_world_island_field_v3.py (Agent K, 2026-10-01; R112-3; PROPOSED) -- v2 + the radial canyon islands' erodibility
(spec `radial_v3.field`): a lower planeze / canyon contrast, a smooth course weakness instead of a hard band, and a
structural anisotropic noise along the island's trend. Islands without `radial_v3` == v2 bit for bit.
    python l3_world_island_field_v3.py --part <partition dir> --spec <stageH_layout_spec_v3.json> --out <field dir>

l3_world_island_field_v2.py (Agent K, 2026-10-01; R111 + the seam-unit fix; PROPOSED) -- v1 with (1) layout v2's zones
17 (Titha's second, older shield: age key "shield2") and 18 (a rift ridge beyond the main toe: age key "rift"), (2) the
held cells and the gorge trunks labelled with their island's upland unit (type 4, its group; still protected, so Stage D
is unchanged) so seam grade v4 sees no interior seam around them (v1: the held summit graded the young shield into a
58 km ramp, the trunks' walls dammed Mon Alar's side canyons), (3) driver v36's strata constants checked first.
    python l3_world_island_field_v2.py --part <partition dir> --spec <stageH_layout_spec_v2.json> --out <field dir>
On spec v1 / layout v1 every array but upl_type / upl_group / upl_mean / upl_peak on the held and trunk cells is v1's.

l3_world_island_field_v1.py -- Stage H (R107): THE WORLD-ISLAND UPLIFT FIELD (the Stage C field contract of driver
v34 / v35) from the partition and plan surface of l3_world_island_layout_v1 (Agent K, 2026-10-01; PROPOSED for
`v3_new_world/modeling/scripts/`).

    python l3_world_island_field_v1.py --part <partition dir> --spec <stageH_layout_spec_v1.json> --out <field dir>
        [--slug farhold_group] [--age KEY=F,...]

Why a dedicated producer and not Stage C v21: Stage C builds its field from the drawn sheet (heights v13, ranges, the
districts, the L8-era sheet geometry); the world islands have none of these, and their forms are AUTHORED (R107-4/6/9),
not drawn. Every island cell here takes ONE existing driver path -- the type-4 upland (Stage C v11's canyon plateau,
R99): "its start IS the plateau; the driver carves it (no fit)" -- so the plan surface is the surface the landscape model
dissects, the heights stay the author's bands, and the driver needs no new code:
  * the start z_start = the plan (Mon Alar's strata cells pre-compensated through the driver's STRATA BENCH map, so an
    uncut surface comes out at its plan height and only the carved walls step: R107-9's trap benches);
  * u_shape = 1e-4 (no rock uplift: extinct or subsiding islands; the domain needs u > 0), the knee cap upl_peak = start +
    60 m (Stage C v11's), so the model only carves;
  * the AGE of each body (R107-5 / R107-6) is carried by the erodibility: k_mult and d_mult x a per-island factor on the
    one type-4 clock (--upl-t 4: 25 Myr default; with n = 1 stream power, K x f over T == K over f x T): Titha's young
    shield nearly uncut, its plateau shallowly valleyed, the old shields' radial canyons and wet-side cirques, Mon Alar's
    trap dissection;
  * the forms by erodibility structure (lithology, not noise laid on the result): resistant planeze caps (x0.5) and weak
    canyon country (x1.8), cirque cores (x4, channel heads at 4 km2), the trap caprock (x0.5) softening toward the gorges,
    the dissected margin (x1.4), a lithologic variation exp(0.3 n) at 16/8/4 km;
  * Titha's summit (the 6,500 m datum, R15-5) and its caldera held exactly (protect); Mon Alar's seven gorges as canyon
    trunks on their graded floors (protect), cut by the driver's v13 inner gorge after the carve;
  * the cliff arcs as a resistant coastal band (k x 0.1, d x 0.3 within 3 km where the cliff weight > 0.5) on the plan's
    cliff tops (<= 1,100 m, R107-7); the rest of the coast graded by the plan;
  * the plains (Titha's N / W plains and north lobe, Mon Alar's embayment lowlands) held for Stage F, as on the
    continent sheets.
Families: 18 (volcanic) on Titha and the old shields, 5 (plateau) on Mon Alar's trap surface, 18 on its massifs.
"""
import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_noise_v1 as NZ  # noqa: E402
import cearoi_s12_sheet_geom_v2 as SG2  # noqa: E402

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
U_UPL = 1e-4
PEAK_ABOVE_M = 60.0                 # Stage C v11's canyon-plateau knee cap: start + 60 m
GROUP0 = 50000                      # the Stage H upland groups: 50000 + 10 x island id (Stage C uses 20000+/25000+ islands, 30000+ canyons, 40000+ regions)
STRATA = dict(N=5, rise=0.35, blend=0.55)   # == driver v12+ STRATA_N / STRATA_RISE / STRATA_BLEND (checked at run time)
FAMILY = {"titha": 18, "old_shield": 18, "trap_plateau": 5}
CARVE_D = {18: 0.8, 5: 0.6}         # Stage C CARVE[code][1] (d_mult)
# zone -> (k base, channel-initiation area km2); x the island's age factor (k and d) below
ZONE_ENC = {10: (1.0, 30.0), 12: (1.0, 10.0), 13: (0.8, 16.0), 14: (1.2, 10.0),            # Titha (11 caldera held; 15 / 16 plains held)
            17: (1.0, 16.0), 18: (1.0, 30.0),                                                 # v2 (R111): the second shield; a rift ridge beyond the toe
            20: (1.5, 10.0), 21: (4.0, 4.0), 22: (0.5, 24.0), 23: (1.8, 8.0), 24: (1.0, 10.0), 25: (1.0, 16.0),   # old shields
            30: (1.2, 10.0), 31: (0.5, 24.0), 32: (0.8, 16.0), 33: (1.4, 12.0)}            # Mon Alar (34 lowland held)
HELD_ZONES = (15, 16, 34)
START_REL = {10: 6.0, 12: 25.0, 13: 20.0, 14: 25.0, 17: 12.0, 18: 6.0, 20: 40.0, 21: 30.0, 22: 25.0, 23: 30.0, 24: 10.0, 25: 15.0,
             30: 40.0, 31: 30.0, 32: 25.0, 33: 30.0}     # m x (0.5 n12 + 0.3 n6 + 0.2 n3), n clipped +-2.5
AGE_KEY = {10: "shield", 11: "shield", 12: "hills", 13: "plateau", 14: "ramp", 17: "shield2", 18: "rift"}   # v2: 17 / 18 (R111)
LITHO = ((16.0, 0.5), (8.0, 0.3), (4.0, 0.2))
LITHO_AMP = 0.3


def strata_f(zq, cb, ch):
    q_ = np.clip((zq - cb) / max(ch, 1.0), 0.0, 1.0)
    t_ = q_ * STRATA["N"]; fl_ = np.floor(t_); fr_ = t_ - fl_
    sm_ = np.clip((fr_ - (1.0 - STRATA["rise"])) / STRATA["rise"], 0.0, 1.0); sm_ = sm_ * sm_ * (3 - 2 * sm_)
    qb_ = np.minimum((fl_ + sm_) / STRATA["N"], 1.0)
    return cb + ch * ((1.0 - STRATA["blend"]) * q_ + STRATA["blend"] * qb_)


def strata_inv(T, cb, ch):
    g = np.linspace(cb, cb + ch, 200001)
    fg = strata_f(g, cb, ch)
    assert np.all(np.diff(fg) > 0), "the strata map is not strictly increasing"
    return np.interp(T, fg, g)


def check_driver_strata():
    """the driver's constants must be the ones the pre-compensation inverts (read from the installed driver text)."""
    for nm in ("l3_mountain_lem_v36.py", "l3_mountain_lem_v35.py", "l3_mountain_lem_v34.py"):   # v2: v36 first
        p = PROJECT / "v3_new_world/modeling/scripts" / nm
        if p.exists():
            t = p.read_text(encoding="utf-8")
            want = f"STRATA_N, STRATA_RISE, STRATA_BLEND = {STRATA['N']}, {STRATA['rise']}, {STRATA['blend']}"
            assert want in t, f"{nm}: the strata constants differ from {want}"
            return nm
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--slug", default="farhold_group")
    ap.add_argument("--out", required=True)
    ap.add_argument("--age", default="", help="override age factors: ISLAND[:PART]=F,... e.g. W-ISL-02=0.4,W-ISL-01:shield=0.02")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    part = Path(a.part).resolve()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    drv = check_driver_strata()
    P = np.load(part / f"{a.slug}_partition.npz")
    zrec = np.load(part / f"{a.slug}_elev_feathered.npy").astype(np.float64)
    cls = P["cls"]; isl = P["island_id"]; zone = P["zone"]; held = P["held"]; trunk = P["trunk"]; trunk_z = P["trunk_z"]
    cw = P["cliff_w"]; dco = P["dcoast_km"]; lines = P["lines"]
    H, W = cls.shape
    g = SG2.sheet_geom(a.slug, H, W)
    dyk, dxk = g.mean_step_km()
    water = cls == 0
    land = ~water
    # ---- ages (k and d multipliers on the one type-4 clock)
    age = {}
    for name, sp in spec["islands"].items():
        if isinstance(sp["age"], dict):
            for k_, v_ in sp["age"].items():
                age[(int(sp["id"]), k_)] = float(v_)
        else:
            age[(int(sp["id"]), None)] = float(sp["age"])
    for kv in [q for q in a.age.split(",") if q.strip()]:
        lhs, v_ = kv.split("=")
        nm, _, pk = lhs.partition(":")
        iid = int(spec["islands"][nm.strip()]["id"])
        age[(iid, pk.strip() or None)] = float(v_)
    fmap = np.ones((H, W), np.float32)
    for (iid, pk), f in age.items():
        if pk is None:
            fmap[isl == iid] = f
        else:
            zs_ = [z_ for z_, k_ in AGE_KEY.items() if k_ == pk]
            fmap[(isl == iid) & np.isin(zone, zs_)] = f
    kind_of = {int(sp["id"]): sp["kind"] for sp in spec["islands"].values()}
    # ---- the domain: every island cell but the held plains, the held summit and the gorge trunks
    dom = land & ~np.isin(zone, HELD_ZONES) & ~held & ~trunk & (zone > 0)
    # ---- arrays
    u = np.where(dom, U_UPL, 0.0).astype(np.float32)
    family = np.zeros((H, W), np.uint8)
    for iid, kd in kind_of.items():
        family[isl == iid] = FAMILY[kd]
    family[(isl == 5) & (zone == 30)] = 18
    kb = np.ones((H, W), np.float32); acc = np.zeros((H, W), np.float32)
    for zc, (kz, az) in ZONE_ENC.items():
        m = zone == zc
        kb[m] = kz; acc[m] = az
    # v3 (R112-3): the radial canyon islands' planeze / canyon contrast and the planeze's channel heads
    rv3 = {int(sp_["id"]): sp_["radial_v3"] for sp_ in spec["islands"].values() if sp_.get("radial_v3")}
    v3m = np.isin(isl, list(rv3)) if rv3 else np.zeros((H, W), bool)
    for iid_, rc_ in rv3.items():
        fz_ = rc_["field"]
        mi_ = isl == iid_
        kb[mi_ & (zone == 22)] = fz_["k22"]; kb[mi_ & (zone == 23)] = fz_["k23"]
        acc[mi_ & (zone == 22)] = fz_["acc22"]; acc[mi_ & (zone == 23)] = fz_["acc23"]
    # lithologic variation (seeded, full-frame: a window run sees the full sheet's field)
    nz = np.zeros((H, W), np.float64)
    for sc, wt in LITHO:
        nz += wt * NZ.value_noise((H, W), sc / dyk, a.slug, "world_island_field_v1", "litho", int(sc), octaves=2)
    nz /= max(float(nz[land].std()), 1e-9)
    kv = np.exp(LITHO_AMP * np.clip(nz, -2.5, 2.5))
    # line weakness: Titha's gullies x2 within 1.5 km; the old shields' canyon courses x1.5 within 3 km
    def near(bit, km):
        mm = (lines & bit) > 0
        if not mm.any():
            return np.zeros((H, W), bool), np.full((H, W), 1e9)
        d = ndimage.distance_transform_edt(~mm, sampling=(dyk, dxk))
        return d <= km, d
    gl, _ = near(8, 1.5)
    c1, _ = near(1, 3.0)
    c2, _ = near(2, 2.0)
    kb = np.where(gl & (zone == 10), kb * 2.0, kb)
    kb = np.where((c1 | c2) & np.isin(zone, (22, 23)) & ~v3m, kb * 1.5, kb)
    v3rep = {}
    if rv3:                                       # v3: a smooth course weakness + a structural anisotropic erodibility
        _, d1v = near(1, 0.0); _, d2v = near(2, 0.0)
        for iid_, rc_ in rv3.items():
            fz_ = rc_["field"]
            mi_ = (isl == iid_) & np.isin(zone, (22, 23))
            (a1_, s1_), (a2_, s2_) = fz_["weak_dom"], fz_["weak_minor"]
            kb = np.where(mi_, kb * (1.0 + a1_ * np.exp(-d1v / s1_)) * (1.0 + a2_ * np.exp(-d2v / s2_)), kb)
            an_ = fz_["aniso"]
            ys_, xs_ = np.nonzero(isl == iid_)
            ya_, yb_, xa_, xb_ = ys_.min(), ys_.max() + 1, xs_.min(), xs_.max() + 1
            Lq = int(1.5 * max(yb_ - ya_, xb_ - xa_)) + 8
            base_ = NZ.value_noise((Lq, Lq), an_["scale_km"] / dyk, a.slug, "world_island_field_v3", "aniso", int(iid_), octaves=2)
            base_ = (base_ - base_.mean()) / max(float(base_.std()), 1e-9)
            th_ = np.radians(rc_["trend_deg"])
            Yq, Xq = np.mgrid[ya_:yb_, xa_:xb_]
            cyq, cxq = 0.5 * (ya_ + yb_), 0.5 * (xa_ + xb_)
            uu = -(Yq - cyq) * np.cos(th_) + (Xq - cxq) * np.sin(th_)       # along the trend (km ~ cells)
            vv = (Yq - cyq) * np.sin(th_) + (Xq - cxq) * np.cos(th_)        # across
            nq = ndimage.map_coordinates(base_, [vv + Lq / 2.0, uu / an_["stretch"] + Lq / 2.0], order=1, mode="reflect")
            sub_ = kv[ya_:yb_, xa_:xb_]
            mloc = isl[ya_:yb_, xa_:xb_] == iid_
            sub_[mloc] = sub_[mloc] * np.exp(an_["amp"] * np.clip(nq[mloc], -2.5, 2.5))
            v3rep[str(iid_)] = dict(k22=fz_["k22"], k23=fz_["k23"], acc22=fz_["acc22"], acc23=fz_["acc23"], weak_dom=fz_["weak_dom"], weak_minor=fz_["weak_minor"],
                                    aniso=an_, trend_deg=rc_["trend_deg"])
    # Mon Alar: the caprock softens toward the gorges (Stage C v11's 0.5 -> 1.5 at the trunk)
    _, dgr = near(4, 0.0)
    kb = np.where((isl == 5) & np.isin(zone, (31, 32, 33)), kb * (1.0 + 1.0 * np.exp(-dgr / 25.0)), kb)
    k = (kb * kv * fmap).astype(np.float32)
    dm = np.zeros((H, W), np.float32)
    for code, dd in CARVE_D.items():
        dm[family == code] = dd
    dm = (dm * fmap).astype(np.float32)
    # the cliff arcs: a resistant coastal band
    rb = land & (cw > 0.5) & (dco <= spec["coast"]["resistant_band_km"])
    k[rb] *= spec["coast"]["resistant_k"]; dm[rb] *= spec["coast"]["resistant_d"]
    # ---- the start, the knee cap, the strata (Mon Alar)
    # the seeded multi-scale START RELIEF (12 / 6 / 3 km; the driver's family roughness skips upland cells, and Stage C v13
    # gives its canyon plateaus their own: without it the network froze onto straight D8 lines on the smooth plan, the
    # first Titha window); amplitude by zone, full-frame noise
    rel = np.zeros((H, W), np.float64)
    for sc, wt in ((12.0, 0.5), (6.0, 0.3), (3.0, 0.2)):
        f_ = NZ.value_noise((H, W), max(2.0, sc / dyk), a.slug, "world_island_field_v1", "start_rel", int(sc), octaves=2)
        rel += wt * np.clip(f_, -2.5, 2.5)
    amp = np.zeros((H, W), np.float32)
    for zc, am in START_REL.items():
        amp[zone == zc] = am
    # tapered over the lowest 150 m (no start below the sea at the coast), never below min(plan, 1 m)
    zplan = np.where(dom, np.maximum(zrec + amp * rel * np.clip(zrec / 150.0, 0.0, 1.0), np.minimum(zrec, 1.0)), zrec)
    zs = zplan.copy()
    cbase = np.zeros((H, W), np.float32); chgt = np.zeros((H, W), np.float32)
    st = spec["islands"]["W-ISL-05"]["strata"]
    sm = dom & (isl == 5) & np.isin(zone, (31, 32, 33))
    if sm.any():
        zplan[sm] = np.minimum(zplan[sm], st["cbase_m"] + st["chgt_m"] - PEAK_ABOVE_M)
        assert float(zplan[sm].max()) + PEAK_ABOVE_M <= st["cbase_m"] + st["chgt_m"], "a strata cell's cap exceeds the strata height (the bench map would flatten it)"
        zs[sm] = strata_inv(zplan[sm], st["cbase_m"], st["chgt_m"])
        cbase[sm] = st["cbase_m"]; chgt[sm] = st["chgt_m"]
        pre_err = float(np.abs(strata_f(zs[sm], st["cbase_m"], st["chgt_m"]) - zplan[sm]).max())
    else:
        pre_err = None
    zs[trunk] = trunk_z[trunk]
    zs[water] = 0.0
    zs = zs.astype(np.float32)
    # v2 THE SEAM-UNIT FIX: the held cells and the gorge trunks (not those in the held lowland) carry their island's upland
    # label; they stay protected (u = 0: the driver reads the labels only inside its domain), so seam grade v4 sees one unit
    unit = dom | ((held | trunk) & land & (isl > 0) & (zone > 0) & ~np.isin(zone, HELD_ZONES))
    upl_type = np.where(unit, 4, 0).astype(np.uint8)
    upl_group = np.where(unit, GROUP0 + 10 * isl.astype(np.int32), 0).astype(np.int32)
    upl_mean = np.where(unit, zs, 0.0).astype(np.float32)
    upl_peak = np.where(unit, zs + PEAK_ABOVE_M, 0.0).astype(np.float32)
    ceiling = np.full((H, W), np.inf, np.float32); ceiling[dom] = upl_peak[dom]
    protect = water | held | trunk
    outlets = water.copy(); outlets[0, :] = outlets[-1, :] = outlets[:, 0] = outlets[:, -1] = True
    outlets &= ~(protect & ~water)
    k[~dom] = 1.0; acc[~dom] = 0.0; dm[~dom] = np.where(protect[~dom], 1.0, dm[~dom])
    lem_extra = dom.copy()
    out.mkdir(parents=True)
    np.savez_compressed(out / f"{a.slug}_uplift_field.npz", u_shape=u, k_mult=k, z_start=zs, ceiling=ceiling, family=family,
                        protect=protect, outlets=outlets, glacial=np.zeros((H, W), bool), acc_crit_km2=acc, d_mult=dm,
                        fjord_intensity=np.zeros((H, W), np.float32), lem_extra=lem_extra, upl_type=upl_type, upl_group=upl_group,
                        upl_mean=upl_mean, upl_peak=upl_peak, lone_target=np.zeros((H, W), np.float32), pass_col=np.zeros((H, W), bool),
                        canyon_trunk=trunk, canyon_base=cbase, canyon_h=chgt)
    pname = part.name if part.parent == RF.resolve() else str(part)
    isl_rep = {}
    for name, sp in spec["islands"].items():
        iid = int(sp["id"]); m = isl == iid
        if not m.any():
            continue
        dmm = dom & m
        isl_rep[name] = dict(id=iid, kind=sp["kind"], family=FAMILY[sp["kind"]], domain_px=int(dmm.sum()), held_plain_px=int((m & np.isin(zone, HELD_ZONES)).sum()),
                             held_px=int((m & (held | trunk)).sum()), age=({k_[1] or "all": v_ for k_, v_ in age.items() if k_[0] == iid}),
                             k_mult_p10_p50_p90=[round(float(np.percentile(k[dmm], q)), 4) for q in (10, 50, 90)] if dmm.any() else None,
                             d_mult_p50=round(float(np.median(dm[dmm])), 4) if dmm.any() else None,
                             resistant_band_px=int((rb & m).sum()), start_max_m=round(float(zs[m].max()), 1))
    rep = dict(producer=Path(__file__).name, slug=a.slug, generation=out.name, date=str(date.today()),
               authority="R107-4/5/6/7/8/9 (Stage H, the Farhold world islands); R99 / Stage C v11 (the type-4 explicit plateau path); R15-5 (the 6,500 m datum); R96 / R106-4 / R107-7 (cliffs, the 1,100 m cap)",
               inputs=dict(partition=pname, spec=str(a.spec), spec_name=spec["spec"]),
               encoding=dict(path="type-4 upland (explicit plateau start, no fit; Stage C v11 canyon-plateau contract)", u_shape=U_UPL, knee_cap_above_start_m=PEAK_ABOVE_M,
                             group0=GROUP0, zones={str(z_): dict(k=kz, acc_km2=az) for z_, (kz, az) in ZONE_ENC.items()}, held_zones=list(HELD_ZONES),
                             litho=dict(scales_km=[s_ for s_, _ in LITHO], amp=LITHO_AMP), carve_d=CARVE_D, families=FAMILY,
                             start_relief=dict(zones_m={str(k_): v_ for k_, v_ in START_REL.items()}, scales_km=[12, 6, 3], weights=[0.5, 0.3, 0.2], clip=2.5),
                             strata=dict(st, **STRATA, checked_against=drv, precomp_max_err_m=pre_err),
                             cliffs=dict(resistant_band_km=spec["coast"]["resistant_band_km"], k=spec["coast"]["resistant_k"], d=spec["coast"]["resistant_d"])),
               radial_v3=v3rep or None,                                                   # v3
               islands=isl_rep, counts=dict(domain_px=int(dom.sum()), land_px=int(land.sum()), protect_land_px=int((protect & land).sum()),
                                            unit_px=int(unit.sum()), unit_held_or_trunk_px=int((unit & ~dom).sum())))   # v2
    (out / f"{a.slug}_uplift_table.json").write_text(json.dumps(rep, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    f = 3
    s = (slice(0, H, f), slice(0, W, f))

    def gray(v, lo_, hi_):
        gg = np.clip((v - lo_) / max(hi_ - lo_, 1e-9), 0, 1)
        return (np.stack([gg] * 3, -1) * 255).astype(np.uint8)
    tiles = [("k_mult (log2, -4..2)", gray(np.where(land, np.log2(np.maximum(k, 1e-3)), -4)[s], -6, 2)),
             ("acc_crit km2 (0..30)", gray(acc[s], 0, 30)), ("z_start (0..2,600 m)", gray(zs[s], 0, 2600)),
             ("domain (white) / held (grey)", gray((dom * 2 + (land & ~dom))[s].astype(np.float32), 0, 2))]
    th_, tw_ = tiles[0][1].shape[:2]
    cv = Image.new("RGB", (4 * (tw_ + 8), th_ + 40), (250, 250, 250)); d = ImageDraw.Draw(cv)
    d.text((6, 6), f"l3_world_island_field_v3 {a.slug}: the type-4 encoding (1/{f})", fill=(10, 10, 10))
    for i, (lab_, im) in enumerate(tiles):
        x0 = i * (tw_ + 8)
        cv.paste(Image.fromarray(im), (x0, 36)); d.text((x0 + 4, 22), lab_, fill=(10, 10, 10))
    cv.save(out / f"{a.slug}_uplift_field_plate.png")
    print(json.dumps(rep["counts"]), json.dumps({k_: {kk: vv for kk, vv in v_.items() if kk in ("domain_px", "age", "k_mult_p10_p50_p90")} for k_, v_ in isl_rep.items()}), "precomp err", pre_err, flush=True)


if __name__ == "__main__":
    main()
