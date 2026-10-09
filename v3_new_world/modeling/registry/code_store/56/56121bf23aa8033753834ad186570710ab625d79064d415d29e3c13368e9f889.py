"""Scratch (agent_I): v3 edits, part A -- the adaptive ramp position (river / room shift), keep 0.10, the valley fill."""
from pathlib import Path
p = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_seam_grade_v3.py")
s = p.read_text(encoding="utf-8")


def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:80])
    s = s.replace(a, b)


# ---- constants
rep('''FOOT_ROOM = 0.9 ''', '''RIVER_KM2 = 250.0                       # v3: a river = the input's channel draining >= 250 km2 (--river-km2)
RIVER_COS = 0.5                         # v3: ... that does not flow OUTWARD (cos(its flow, the seam's outward normal) < 0.5): along the foot or toward it
SHIFT_MAX = 0.8                         # v3: the ramp shifts inward at most to a = 0.8 w (v1's cut-back reached 0.86 w; --shift-max)
VALLEY_MIN_M = 50.0                     # v3: a feature-side valley = the connected cells the full ramp would raise >= 50 m above their base-limited target
FOOT_ROOM = 0.9 ''')

# ---- ramp_place (after ramp_span)
rep('''def smoothstep_inv(y):''', '''def ramp_place(w0, room, river, foot_room, shift_max, wmin):
    """v3: the ADAPTIVE RAMP POSITION of a seam asking width w0 with `room` km of land and `river` km to the first river
    (drainage >= RIVER_KM2, not flowing outward) straight out of it. The v2 placement (a = w/3 inside, 2w/3 outside) stands
    where its outward reach ((1 - a/w) + RAMP_FADE) x w x (1 + W_VAR) fits within FOOT_ROOM x min(room, river); else the
    ramp SHIFTS INWARD by the shortfall (its width, the grade, kept): a/w = 1 + RAMP_FADE - FOOT_ROOM x min / ((1 + W_VAR)
    w0), at most shift_max; where the water is still within reach at shift_max the ramp narrows too (v2's fallback: no new
    sea cliff). Returns (w, a/w, case 0 in place / 1 room / 2 river, narrowed)."""
    fr = foot_room if foot_room > 0 else FOOT_ROOM
    k = 1.0 + W_VAR
    L_room = fr * room / k
    L_riv = fr * river / k
    L = np.minimum(L_room, L_riv)
    need = 1.0 + RAMP_FADE - L / np.maximum(w0, 1e-9)
    a_frac = np.clip(need, TOP_FRAC, shift_max)
    case = np.where(need > TOP_FRAC + 1e-9, np.where(L_room <= L_riv, 1, 2), 0).astype(np.int8)
    reach = ((1.0 - a_frac) + RAMP_FADE) * w0
    narrowed = L_room < reach - 1e-9
    w = np.where(narrowed, np.maximum(L_room / ((1.0 - a_frac) + RAMP_FADE), wmin), w0)
    return w, a_frac, case, narrowed


def river_distance(ys, xs, ny, nx, chan, rec, dy, dx, smax):
    """v3: per seam cell, the distance (km) straight out along its normal to the first river cell (chan) whose flow (its
    D8 receiver on the filled input) does not point outward (cos < RIVER_COS); inf beyond smax."""
    H, W = chan.shape
    d = np.full(ys.size, np.inf)
    st = 0.5 * min(dy, dx)
    for s_ in np.arange(0.0, smax + 1e-9, st):
        live = ~np.isfinite(d)
        if not live.any():
            break
        i_ = np.nonzero(live)[0]
        py = np.clip(np.rint(ys[i_] + s_ * ny[i_] / dy), 0, H - 1).astype(np.int64)
        px = np.clip(np.rint(xs[i_] + s_ * nx[i_] / dx), 0, W - 1).astype(np.int64)
        c = chan[py, px]
        if not c.any():
            continue
        i_, py, px = i_[c], py[c], px[c]
        r = rec[py * W + px].astype(np.int64)
        fy = np.where(r >= 0, r // W - py, 0) * dy
        fx = np.where(r >= 0, r % W - px, 0) * dx
        cosf = (fy * ny[i_] + fx * nx[i_]) / np.maximum(np.hypot(fy, fx), 1e-9)
        ok = cosf < RIVER_COS
        d[i_[ok]] = s_
    return d


def smoothstep_inv(y):''')

# ---- grade_cluster: the valley fill (feature side, base mode)
rep('''margin=None, carry_km2=None, feature_side="base", foot_base=False):''',
    '''margin=None, carry_km2=None, feature_side="base", foot_base=False, chan=None, valley_fill=True):''')
rep('''        # a FJORD UPLAND's own side is only lowered: its fjords are its character (R94, the Norway-calibrated carve);
        # the base median does not tell a fjord from a foot in its dissected edge (Kethara: a fjord floor at 66 m went
        # to 2,134 m)
        tgt_h = np.where(ucls[un] == C_FJORD, np.minimum(zc, tgt), tgt_b)''',
    '''        # v3: THE VALLEY FILL -- a connected feature-side valley the full ramp would raise >= VALLEY_MIN_M above its
        # base-limited target takes the full ramp (v1's fill) when no river (drainage >= RIVER_KM2) runs in it or on its
        # rim; a valley with a river keeps the base limit (its river kept)
        if valley_fill and chan is not None:
            dv_ = high & (tgt > tgt_b + VALLEY_MIN_M) & (ucls[un] != C_FJORD) & lc
            if dv_.any():
                lab_v, nv_ = ndimage.label(dv_, np.ones((3, 3), bool))
                chn_ = ndimage.binary_dilation(chan[ya:yb, xa:xb], np.ones((3, 3), bool))
                has_ = np.zeros(nv_ + 1, bool); has_[np.unique(lab_v[dv_ & chn_])] = True
                fill_ = (lab_v > 0) & ~has_[lab_v]
                valleys = [int((~has_[1:]).sum()), int(has_[1:].sum()), int(fill_.sum())]
                tgt_b = np.where(fill_, tgt, tgt_b)
                del lab_v, chn_, fill_
            del dv_
        # a FJORD UPLAND's own side is only lowered: its fjords are its character (R94, the Norway-calibrated carve);
        # the base median does not tell a fjord from a foot in its dissected edge (Kethara: a fjord floor at 66 m went
        # to 2,134 m)
        tgt_h = np.where(ucls[un] == C_FJORD, np.minimum(zc, tgt), tgt_b)''')
rep('''    if feature_side == "base":
        # v2: a feature cell below the ramp''', '''    valleys = [0, 0, 0]
    if feature_side == "base":
        # v2: a feature cell below the ramp''')
rep('''feature_side_changed=int((ch & high).sum()), carried_drainage_cells=carried,''',
    '''feature_side_changed=int((ch & high).sum()), carried_drainage_cells=carried,
               valleys_filled=valleys[0], valleys_with_river_kept=valleys[1], valley_fill_cells=valleys[2],''')
rep('''feature_side=a.feature_side, foot_base=a.foot_base)
            clus_rows''', '''feature_side=a.feature_side, foot_base=a.foot_base, chan=chan, valley_fill=not a.no_valley_fill)
            clus_rows''')
rep('''feature_side=a.feature_side, foot_base=a.foot_base)
                pass2''', '''feature_side=a.feature_side, foot_base=a.foot_base, chan=chan, valley_fill=not a.no_valley_fill)
                pass2''')

# ---- CLI
rep('''    ap.add_argument("--keep-share", type=float, default=0.12)''', '''    ap.add_argument("--keep-share", type=float, default=0.10, help="v3: 0.10 (the author's lower bound; v1 / v2 0.12)")''')
rep('''    ap.add_argument("--auto-crops"''', '''    ap.add_argument("--river-km2", type=float, default=RIVER_KM2, help="v3: a river = an input channel draining >= this many km2 (the ramp does not dam it; a valley holding one is not filled)")
    ap.add_argument("--shift-max", type=float, default=SHIFT_MAX, help="v3: the ramp shifts inward at most to a = shift_max x w (0.3333 = v2's fixed placement)")
    ap.add_argument("--no-valley-fill", action="store_true", help="v3: no valley fill on the feature side (v2's base limit everywhere)")
    ap.add_argument("--auto-crops"''')

# ---- the drainage + the placement in main
rep('''    ramp_rows = []; Wall = {}; clus_rows = []; pass2 = None; foot_room_rows = []; dbg0 = {}''',
    '''    ramp_rows = []; Wall = {}; clus_rows = []; pass2 = None; foot_room_rows = []; dbg0 = {}; place_rows = []
    # v3: the INPUT's drainage (the whole sheet): the rivers the ramp must not dam, the valleys it may fill
    chan = None; rec_in = None
    if not a.dry and S["graded"].any():
        t_ = time.perf_counter()
        acc_in, rec_in = input_drainage(z_in, land, water, dy, dx)
        chan = land & (acc_in >= a.river_km2)
        say(f"input drainage: {time.perf_counter() - t_:.1f} s; river cells (>= {a.river_km2:g} km2) {int(chan.sum())}")
        del acc_in''')
rep('''    S["room_capped"] = np.zeros(ys.size, bool)     # the seam's outward room is shorter than the ramp the drop asks''',
    '''    S["room_capped"] = np.zeros(ys.size, bool)     # the seam's outward room is shorter than the ramp the drop asks
    S["river"] = np.full(ys.size, np.inf)            # v3: km straight out to the first river not flowing outward
    S["case"] = np.zeros(ys.size, np.int8)           # v3: the ramp's placement: 0 in place (v2), 1 shifted for the water, 2 shifted for a river
    S["narrowed"] = np.zeros(ys.size, bool)          # v3: still too long for the water at shift_max: narrowed (v2's fallback)
    if chan is not None and gsel.size:
        smax_ = ((1.0 - TOP_FRAC) + RAMP_FADE) * W_MAX_KM * (1.0 + W_VAR)
        S["river"][gsel] = river_distance(ys[gsel], xs[gsel], ny[gsel], nx[gsel], chan, rec_in, dy, dx, smax_)
        del rec_in''')
rep('''            wr_, af_, cap_ = ramp_span(w_s, S["room"][gi], a.foot_room, wmin)
            S["room_capped"][gi] = cap_
            if a.foot_room > 0:
                S["w_s"][gi] = wr_; S["a_s"][gi] = af_
                w_s = S["w_s"][gi]
                foot_room_rows.append(dict(unit=int(u), limited_cells=int(cap_.sum()), of=int(gi.size)))''',
    '''            # v3: THE ADAPTIVE POSITION -- in place (v2) where the outward part has room and dams no river; shifted inward
            # by the shortfall where the water or a river along / toward the foot lies within its reach (the grade kept);
            # narrowed only where the water is still within reach at shift_max
            wr_, af_, case_, nar_ = ramp_place(w_s, S["room"][gi], S["river"][gi], a.foot_room, a.shift_max, wmin)
            # the shift is held along the seam (a smoothed shoulder, the peaks kept)
            af_ = np.maximum(af_, smooth_on_seam(af_, ys[gi] - ya_, xs[gi] - xa_, sh_, (W_SMOOTH_KM / dy, W_SMOOTH_KM / dx)))
            S["case"][gi] = case_; S["narrowed"][gi] = nar_; S["room_capped"][gi] = nar_
            S["w_s"][gi] = wr_; S["a_s"][gi] = af_
            w_s = S["w_s"][gi]
            foot_room_rows.append(dict(unit=int(u), limited_cells=int(nar_.sum()), of=int(gi.size)))
            shift_ = (af_ - TOP_FRAC) * S["w0_s"][gi]
            place_rows.append(dict(unit=int(u), cls=CLASS_NAME[int(ucls[u])], sub=int(usub[u]), graded_cells=int(gi.size),
                                   in_place=int((case_ == 0).sum()), shifted_room=int((case_ == 1).sum()), shifted_river=int((case_ == 2).sum()),
                                   narrowed=int(nar_.sum()), a_over_w_p50_max=[round(float(np.median(af_)), 3), round(float(af_.max()), 3)],
                                   shift_km_p50_p90_max=[round(float(np.percentile(shift_, q)), 1) for q in (50, 90)] + [round(float(shift_.max()), 1)]))''')
rep('''                                  a_over_w=TOP_FRAC))''', '''                                  a_over_w_p10_p50_p90=[round(float(np.percentile(S["a_s"][gi], q)), 3) for q in (10, 50, 90)]))''')
rep('''            w2_ = np.minimum(S["w0_s"][res] * GRADE2_WIDEN, W_MAX_KM)
            if a.foot_room > 0:      # the widened ramp: a = w/3 of the widened width, its foot still on land
                w2_, af2_, _ = ramp_span(w2_, S["room"][res], a.foot_room, wmin)
                S["a_s"][res] = af2_
            S["w_s"][res] = w2_''', '''            w2_ = np.minimum(S["w0_s"][res] * GRADE2_WIDEN, W_MAX_KM)
            w2_, af2_, _, _ = ramp_place(w2_, S["room"][res], S["river"][res], a.foot_room, a.shift_max, wmin)   # v3: the widened ramp placed the same way
            S["a_s"][res] = np.maximum(af2_, S["a_s"][res])
            S["w_s"][res] = w2_''')
p.write_text(s, encoding="utf-8")
print("ok")
