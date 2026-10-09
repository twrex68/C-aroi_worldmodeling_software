"""Scratch (agent_I): v3 edits, part C -- the shifted zone lowers only; valley fill only at valley seams; smoother a."""
from pathlib import Path
p = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_seam_grade_v3.py")
s = p.read_text(encoding="utf-8")


def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:80])
    s = s.replace(a, b)


rep('''VALLEY_MIN_M = 50.0 ''', '''VALLEY_RIM = 0.5                        # v3: a VALLEY SEAM: the land straight out (within the ramp's outward part) rises again >= 0.5 x the drop above the foot (an upland across the valley)
A_SMOOTH_KM = 15.0                      # v3: the shift held along the seam: a/w = max(a/w, its 15 km along-seam mean) (a shoulder, no step between stretches)
A_FIELD_KM = 10.0                       # v3: ... and the a field in the cluster smoothed over 10 km (the nearest-seam switch deep inside the feature)
VALLEY_MIN_M = 50.0 ''')

# grade_cluster: the a field smoother, the v2 band, the valley-seam field
rep('''    topn = field(S["top_s"][inc]); footn = field(S["foot_s"][inc]); wn = field(S["w_s"][inc]); an = field(S["a_s"][inc]); r0n = field(S["z0_s"][inc])''',
    '''    topn = field(S["top_s"][inc]); footn = field(S["foot_s"][inc]); wn = field(S["w_s"][inc]); r0n = field(S["z0_s"][inc])
    # v3: the shift varies between seams: a smoothed wider (a nearest-seam switch deep inside the feature would draw a line)
    an = ndimage.gaussian_filter(S["a_s"][inc][k].astype(np.float64), (A_FIELD_KM / dy, A_FIELD_KM / dx), mode="nearest")
    band0 = TOP_FRAC * field(S["w0_s"][inc])          # v3: the v2 band on the feature side (w/3 of the width the drop asks)
    vseam = field(S["valley"][inc].astype(np.float64)) > 0.5 if "valley" in S else np.zeros(sh, bool)''')
rep('''        if valley_fill and chan is not None:
            dv_ = high & (tgt > tgt_b + VALLEY_MIN_M) & (ucls[un] != C_FJORD) & lc''',
    '''        if valley_fill and chan is not None:
            dv_ = high & (tgt > tgt_b + VALLEY_MIN_M) & (ucls[un] != C_FJORD) & lc & vseam & (d >= -band0)''')
rep('''    tgt = np.where(high, tgt_h, np.maximum(zc, tgt_f))
    del tgt_f''', '''    # v3: deeper than the v2 band (the zone the shift adds) the feature's side is only LOWERED -- the cut-back rounds the
    # edge, the valleys cut into it keep their floors (raising them there filled SI-2b's dome valleys by 1.6 km)
    tgt_h = np.where(d < -band0, np.minimum(zc, tgt_h), tgt_h)
    tgt = np.where(high, tgt_h, np.maximum(zc, tgt_f))
    del tgt_f''')

# unit prep: the valley-seam flag and the wider along-seam shoulder
rep('''            af_ = np.maximum(af_, smooth_on_seam(af_, ys[gi] - ya_, xs[gi] - xa_, sh_, (W_SMOOTH_KM / dy, W_SMOOTH_KM / dx)))''',
    '''            af_ = np.maximum(af_, smooth_on_seam(af_, ys[gi] - ya_, xs[gi] - xa_, sh_, (A_SMOOTH_KM / dy, A_SMOOTH_KM / dx)))
            # v3: a VALLEY SEAM: straight out, within the outward part of the v2 ramp, the land rises again >= VALLEY_RIM x
            # the drop above the foot (the seam lies in a valley between two uplands: Majoranas)
            rim_ = np.full(gi.size, -np.inf)
            lim_ = (1.0 - TOP_FRAC) * S["w0_s"][gi]
            for s_ in np.arange(0.5 * step, float(lim_.max()) + 1e-9, max(0.5 * step, 0.5)):
                py_ = np.clip(np.rint(ys[gi] + s_ * ny[gi] / dy), 0, H - 1).astype(np.int64)
                px_ = np.clip(np.rint(xs[gi] + s_ * nx[gi] / dx), 0, W - 1).astype(np.int64)
                ok_ = land[py_, px_] & (s_ <= lim_)
                rim_ = np.where(ok_, np.maximum(rim_, z_in[py_, px_]), rim_)
            S["valley"][gi] = (rim_ - foot_s) > VALLEY_RIM * np.maximum(D_s, 1.0)''')
rep('''    S["narrowed"] = np.zeros(ys.size, bool)          # v3: still too long for the water at shift_max: narrowed (v2's fallback)''',
    '''    S["narrowed"] = np.zeros(ys.size, bool)          # v3: still too long for the water at shift_max: narrowed (v2's fallback)
    S["valley"] = np.zeros(ys.size, bool)            # v3: a valley seam (an upland across the foot's valley)''')
# report: valley seams
rep('''                     valley_fill=dict(rule=f"a feature-side valley the full ramp would raise >= {VALLEY_MIN_M:g} m above its base-limited target is filled (v1) only when no river (>= river_km2) runs in it or on its rim",
                                      valleys_filled=vf_[0], valleys_with_river_kept=vf_[1], cells_filled=vf_[2]),''',
    '''                     valley_fill=dict(rule=f"at a VALLEY SEAM (straight out, within the v2 ramp's outward part, the land rises again >= {VALLEY_RIM:g} x the drop above the foot: "
                                           f"an upland across the valley) a feature-side valley within the v2 band (w/3) that the full ramp would raise >= {VALLEY_MIN_M:g} m above "
                                           "its base-limited target is filled (v1) only when no river (>= river_km2) runs in it or on its rim; deeper than the band the feature side is only lowered",
                                      valley_seam_km=round(float(gl_[S["valley"][gs_]].sum()), 1) if gs_.size else 0.0,
                                      valley_seam_cells=int(S["valley"][gs_].sum()) if gs_.size else 0,
                                      valleys_filled=vf_[0], valleys_with_river_kept=vf_[1], cells_filled=vf_[2]),''')
rep('''                        placement_case=S["case"], narrowed=S["narrowed"],''', '''                        placement_case=S["case"], narrowed=S["narrowed"], valley_seam=S["valley"],''')
p.write_text(s, encoding="utf-8")
print("ok")
