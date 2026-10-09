r"""make_mountain_interiors_v8.py (Builder I8, 2026-10-03) -- builds l3_mountain_interiors_v8.py from builder_I7's
INSTALLED-STYLE l3_mountain_interiors_v7.py (sha256 c80bfabe...81fd1f), modelled on builder_I7/make_mountain_interiors_v7.py.

v8 = v7 + two precise fixes (integrator review of builder_I7's ET pass A output):
  1. --lift-remap: interior_floor()'s deficit-fill lift currently raises EVERY applied cell (including RANGE/LONE
     mountain cells near the interior boundary, within --blend-km) by w x ctaper x deficit, with no regard for how
     high that cell already stands. This remaps the lift by clamp((crest - Z) / (crest - vfloor), 0, 1): a cell at
     the regional low V gets the full deficit, a cell AT OR ABOVE the local crest field C gets none, in between
     proportionally less. C and V are the SAME crest / vfloor fields the floor target itself already uses. R121-2:
     a MINIMUM for basin floors, not an uplift of ranges.
  2. --pass-open-grade S: pass_plains() currently raises every corridor cell to a base/saddle target with only a
     narrow inward taper (--pass-edge-taper-km); where the corridor's edge faces low non-mountain land, this is a
     step of 1,500 m+ over ~10 km. Marks each corridor's "open" edge cells (a non-corridor, non-mountain land
     neighbour more than 150 m below the corridor's own local target), builds the in-corridor distance to the
     nearest open edge (d_open, km) and the (10-km-smoothed) lowland height just outside it (Z_open_edge), and caps
     the corridor's target (and its base floor) at Z_open_edge + S x 1000 x d_open -- a ramp instead of a step.
     Edges against mountains (no open neighbour) are unaffected.
Both flags default OFF => v8 is bit-exact to v7 (--dry and a real-window diff both prove it).

Usage: python make_mountain_interiors_v8.py [--check]
"""
import hashlib, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\builder_I7\l3_mountain_interiors_v7.py")
OUT = HERE / "l3_mountain_interiors_v8.py"
SRC_SHA = "c80bfabecfabc9fa3f176cd3756b7f9b1aa82d26a679da2f637d0bae3281fd1f"

REPL = [
    # ---- 1. docstring header ----------------------------------------------------------------------------------
    (r'''r"""l3_mountain_interiors_v7.py (Builder I7, 2026-10-03) -- v6 + three precise fixes (integrator review of''',
     r'''r"""l3_mountain_interiors_v8.py (Builder I8, 2026-10-03) -- v7 + two precise fixes (integrator review of
builder_I7's ET pass A output):
  1. --lift-remap: interior_floor()'s deficit-fill lift raised EVERY applied cell (including RANGE/LONE mountain
     cells near the interior boundary, within --blend-km) by w x ctaper x deficit regardless of how high the
     cell already stood -- on ET, 24.5% of RANGE/LONE cells rose more than 100 m, 1.5% more than 1,000 m, max
     2,910 m. This remaps the lift by clamp((crest - Z) / (crest - vfloor), 0, 1), where crest (C) is the SAME
     flanking-ridge p90 field the floor target uses and vfloor (V) is the SAME regional low percentile: a cell
     at V gets the full deficit, a cell AT OR ABOVE C gets none, in between proportionally less. R121-2: a
     MINIMUM for basin floors, not an uplift of ranges.
  2. --pass-open-grade S: pass_plains() raised every corridor cell to a base/saddle target with only a narrow
     inward taper, so a corridor edge facing low non-mountain land climbed 1,500 m+ in ~10 km (a mesa). This
     marks each corridor's "open" edge cells (a non-corridor, non-mountain land neighbour more than 150 m below
     the corridor's own local target), builds the in-corridor distance to the nearest open edge (d_open, km) and
     the (10-km-smoothed) lowland height just outside it (Z_open_edge), and caps the corridor's target (and its
     base floor) at Z_open_edge + S x 1000 x d_open -- a ramp instead of a step. Edges against mountains are
     unaffected.
Both flags default OFF => v8 is bit-exact to v7.

l3_mountain_interiors_v7.py (Builder I7, 2026-10-03) -- v6 + three precise fixes (integrator review of'''),

    # ---- 2. VERSION --------------------------------------------------------------------------------------------
    (r'''VERSION = "l3_mountain_interiors_v7"''',
     r'''VERSION = "l3_mountain_interiors_v8"'''),

    # ---- 3. new constant ----------------------------------------------------------------------------------------
    (r'''D_TEXTURE_DEFADE_KM = 5.0                             # [v7] re-smooth any texture within this of a just-carved outlet thalweg (PASS B)
SEED = 20260918''',
     r'''D_TEXTURE_DEFADE_KM = 5.0                             # [v7] re-smooth any texture within this of a just-carved outlet thalweg (PASS B)
D_PASS_OPEN_GRADE = 0.0                               # [v8] --pass-open-grade: cap a pass corridor's target ramp slope from an open lowland edge (0 = off)
SEED = 20260918'''),

    # ---- 4. interior_floor(): remap the lift so crest-or-above cells get none of the deficit -----------------------
    (r'''    deficit = np.maximum(0.0, ft_field - vfloor)
    lift = (w * ctaper * deficit).astype(np.float64)              # the smooth blended lift (relief preserved)
    Z1 = Z + lift''',
     r'''    deficit = np.maximum(0.0, ft_field - vfloor)
    if args.lift_remap:
        # [v8] R121-2: the floor is a MINIMUM for basin floors, not an uplift of ranges -- remap the lift by
        # clamp((crest - Z) / (crest - vfloor), 0, 1) so a cell AT OR ABOVE the local crest field gets none of
        # the deficit-fill lift (full deficit at the regional low V, proportionally less approaching the crest
        # C, zero at or above it); C and V are the SAME crest/vfloor fields the floor target itself uses.
        remap = np.clip((crest - Z) / np.maximum(crest - vfloor, 1e-6), 0.0, 1.0)
        lift = (w * ctaper * deficit * remap).astype(np.float64)
        lift_remap_cells = int(((remap < 0.999) & (w * ctaper * deficit > 1.0)).sum())
    else:
        lift = (w * ctaper * deficit).astype(np.float64)              # the smooth blended lift (relief preserved)
        lift_remap_cells = 0
    Z1 = Z + lift'''),

    # ---- 5. interior_floor(): report the remap + keep the [v7] return comment ---------------------------------
    (r'''    report["floor_crest_cap"] = dict(frac=args.floor_crest_cap, cells_changed=cap_cells_changed,
                                     components_changed=cap_components_changed)
    return Zout, floor_min       # [v7] floor_min returned so --interior-hill-texture can clamp to 0.97x it''',
     r'''    report["floor_crest_cap"] = dict(frac=args.floor_crest_cap, cells_changed=cap_cells_changed,
                                     components_changed=cap_components_changed)
    report["lift_remap"] = dict(applied=bool(args.lift_remap), cells_remapped=lift_remap_cells)
    return Zout, floor_min       # [v7] floor_min returned so --interior-hill-texture can clamp to 0.97x it'''),

    # ---- 6. pass_plains(): the open-edge grade cap (replaces the hard base step at an open lowland edge) ----------
    (r'''        target = base + (saddle - base) * sp
        noise = rng.standard_normal(Zl.shape).astype(np.float32)
        noise = ndimage.gaussian_filter(noise, sigma=max(1.0, edge_px / 2))
        sd = noise[mloc].std()
        noise = noise / max(1e-6, sd) * args.pass_var_m
        newz = target + noise
        wedge = np.clip(d_in / max(1.0, edge_px), 0.0, 1.0)
        wedge = wedge * wedge * (3 - 2 * wedge)              # grade to neighbours over edge_px (no step)
        nz = wedge * newz + (1 - wedge) * np.maximum(Zl, np.minimum(Zl, base))
        nz = np.maximum(nz, Zl * (1 - wedge) + base * wedge - args.pass_var_m)   # base is a MINIMUM above the plains
        Zl[mloc] = nz[mloc]
        out[ya:yb, xa:xb] = Zl
        touched[ya:yb, xa:xb] |= mloc
        recs.append(dict(id=int(i), area_km2=round(float(al[mloc].sum()), 0), ridge_mean_m=round(ridge, 1),
                         base_m=round(base, 1), saddle_m=round(saddle, 1),
                         now_p10=round(float(np.percentile(Zl[mloc], 10)), 1),
                         now_max=round(float(Zl[mloc].max()), 1)))''',
     r'''        target = base + (saddle - base) * sp
        base_field = np.full(Zl.shape, base, np.float64)
        open_edge = None; cap_applied_m = 0.0; edge_len_km = 0.0
        if args.pass_open_grade > 0:
            # [v8] --pass-open-grade: an "open" edge cell is a corridor cell with a non-corridor, NON-mountain
            # land neighbour more than 150 m below THIS cell's own local target; cap the target (and the base
            # floor) at Z_open_edge + S x 1000 x d_open_km (d_open: in-corridor distance to the nearest open
            # edge, km; Z_open_edge: the lowland just outside that edge, 10-km-smoothed along it), so the plain
            # ramps UP from the lowland at slope S instead of stepping to the base fraction. Edges against
            # mountains (no open neighbour) are unaffected -- base_field stays the plain scalar there.
            landl = land[ya:yb, xa:xb]
            nonmtn_land = landl & ~mloc & ~mtnl
            OFFS8 = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))
            open_edge_m = np.zeros(mloc.shape, bool)
            outside_val = np.full(mloc.shape, np.inf)
            for oy_, ox_ in OFFS8:
                sh_mask = np.zeros(mloc.shape, bool); sh_Z = np.full(mloc.shape, np.inf)
                ys0, ys1 = max(0, -oy_), mloc.shape[0] - max(0, oy_)
                xs0, xs1 = max(0, -ox_), mloc.shape[1] - max(0, ox_)
                yd0, yd1 = max(0, oy_), mloc.shape[0] - max(0, -oy_)
                xd0, xd1 = max(0, ox_), mloc.shape[1] - max(0, -ox_)
                sh_mask[yd0:yd1, xd0:xd1] = nonmtn_land[ys0:ys1, xs0:xs1]
                sh_Z[yd0:yd1, xd0:xd1] = Zl[ys0:ys1, xs0:xs1]
                cond = mloc & sh_mask & ((target - sh_Z) > 150.0)
                open_edge_m |= cond
                outside_val = np.where(cond, np.minimum(outside_val, sh_Z), outside_val)
            if open_edge_m.any():
                edge_len_km = round(float(open_edge_m.sum()) * med_km, 1)
                sigma_px = max(1.0, 10.0 / med_km)
                have_val = open_edge_m & np.isfinite(outside_val)
                vals = np.where(have_val, outside_val, 0.0)
                wts = have_val.astype(np.float64)
                num = ndimage.gaussian_filter(vals, sigma=sigma_px, mode="nearest")
                den = ndimage.gaussian_filter(wts, sigma=sigma_px, mode="nearest")
                smoothed = np.where(den > 1e-9, num / den, vals)
                _, (iy_, ix_) = ndimage.distance_transform_edt(~open_edge_m, return_indices=True)
                d_open_km = ndimage.distance_transform_edt(~open_edge_m) * med_km
                z_open_edge = smoothed[iy_, ix_]
                cap = z_open_edge + args.pass_open_grade * 1000.0 * d_open_km
                base_field = np.minimum(base_field, cap)
                target_precap = target
                target = np.minimum(target, cap)
                cap_applied_m = float(np.max((target_precap - target)[mloc])) if mloc.any() else 0.0
                open_edge = open_edge_m
        noise = rng.standard_normal(Zl.shape).astype(np.float32)
        noise = ndimage.gaussian_filter(noise, sigma=max(1.0, edge_px / 2))
        sd = noise[mloc].std()
        noise = noise / max(1e-6, sd) * args.pass_var_m
        newz = target + noise
        wedge = np.clip(d_in / max(1.0, edge_px), 0.0, 1.0)
        wedge = wedge * wedge * (3 - 2 * wedge)              # grade to neighbours over edge_px (no step)
        nz = wedge * newz + (1 - wedge) * np.maximum(Zl, np.minimum(Zl, base_field))
        nz = np.maximum(nz, Zl * (1 - wedge) + base_field * wedge - args.pass_var_m)   # base is a MINIMUM above the plains
        Zl[mloc] = nz[mloc]
        out[ya:yb, xa:xb] = Zl
        touched[ya:yb, xa:xb] |= mloc
        open_rec = None
        if open_edge is not None:
            gy_, gx_ = np.gradient(Zl, med_km * 1000.0, med_km * 1000.0)
            slope_after = np.hypot(gy_, gx_)
            open_rec = dict(open_edge_km=edge_len_km, max_cap_applied_m=round(cap_applied_m, 1),
                            max_slope_at_open_edge_after=round(float(np.max(slope_after[open_edge])), 4))
        rec = dict(id=int(i), area_km2=round(float(al[mloc].sum()), 0), ridge_mean_m=round(ridge, 1),
                  base_m=round(base, 1), saddle_m=round(saddle, 1),
                  now_p10=round(float(np.percentile(Zl[mloc], 10)), 1),
                  now_max=round(float(Zl[mloc].max()), 1))
        if open_rec is not None:
            rec.update(open_rec)
        recs.append(rec)'''),

    # ---- 7. argparse: --lift-remap (next to --floor-crest-cap) ------------------------------------------------
    (r'''    ap.add_argument("--floor-crest-cap", type=float, default=D_FLOOR_CREST_CAP,
                    help="[v4] cap the enforced interior floor at this fraction of the local crest field (0 = off)")''',
     r'''    ap.add_argument("--floor-crest-cap", type=float, default=D_FLOOR_CREST_CAP,
                    help="[v4] cap the enforced interior floor at this fraction of the local crest field (0 = off)")
    ap.add_argument("--lift-remap", action="store_true",
                    help="[v8] remap the interior-floor lift by clamp((crest - Z) / (crest - vfloor), 0, 1) so a "
                         "cell at or above the local crest field gets none of the deficit-fill lift (fixes the "
                         "lift raising RANGE/LONE cells near the interior boundary -- R121-2 is a MINIMUM for "
                         "basin floors, not an uplift of ranges); off = v7 (every applied cell gets the full "
                         "w x ctaper x deficit)")'''),

    # ---- 8. argparse: --pass-open-grade (next to --pass-edge-taper-km) ----------------------------------------
    (r'''    ap.add_argument("--pass-edge-taper-km", type=float, default=D_PASS_EDGE_TAPER_KM)''',
     r'''    ap.add_argument("--pass-edge-taper-km", type=float, default=D_PASS_EDGE_TAPER_KM)
    ap.add_argument("--pass-open-grade", type=float, default=D_PASS_OPEN_GRADE,
                    help="[v8] cap a pass corridor's target at Z_open_edge + this slope x 1000 x d_open_km, "
                         "where an 'open' edge cell is a corridor cell with a non-corridor non-mountain land "
                         "neighbour more than 150 m below the corridor's local target; grades the plain UP from "
                         "the lowland at this slope instead of stepping to the base fraction (0 = off, v7's "
                         "abrupt base step)")'''),
]


def main():
    raw = SRC.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SRC_SHA:
        raise SystemExit(f"REFUSED: source sha {sha} != {SRC_SHA}")
    t = raw.decode("utf-8")
    for i, (old, new) in enumerate(REPL):
        n = t.count(old)
        if n != 1:
            raise SystemExit(f"ANCHOR #{i} matched {n} times: {old[:70]!r}")
        t = t.replace(old, new, 1)
    out = t.encode("utf-8")
    osha = hashlib.sha256(out).hexdigest()
    if "--check" in sys.argv:
        cur = OUT.read_bytes() if OUT.exists() else b""
        print("src", sha, "out", osha, "identical" if cur == out else "DIFFERS from on-disk")
        return
    if OUT.exists():
        raise SystemExit(f"REFUSED: {OUT} exists")
    OUT.write_bytes(out)
    print("src", sha, "out", osha)


if __name__ == "__main__":
    main()
