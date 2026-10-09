"""builder_V25PROOF (driver v43, follow-up to the D47/R135 window proof): patch l3_mountain_lem_v41.py ->
l3_mountain_lem_v43.py, GATE LOGIC ONLY -- the `one_summit_per_lone` gate becomes R135-aware. No terrain/array
computation is touched anywhere: both patches below land strictly inside the existing post-model gate block
(after z/dom/zs/z_raw are already final and about to be np.save'd), so the saved _lem*.npy arrays are provably
identical to v41's for any input (proved separately by hash + np.array_equal, not just by this argument).

Why: the window proof found `one_summit_per_lone` turns RED under the v25 (--stamp-base-rise) ON field on 2 of 3
windows (w2: 7/7 lones, w3: 1/1), while every other gate (incl. the plan's named concern, ceiling_zero_exceedance)
stayed green. Direct field inspection (builder_V25PROOF/diag_lone_ties.py) showed why: v41's existing check
compares the component-wide realized max ("top") against ONE scalar target (`ltgt[sll][m].max()`, the max of
`lone_target` over the WHOLE connected cls==5 blob) and fails outright whenever competing near-top pixels (within
0.5 m of top) are spread > 5 km apart. But v25's --stamp-base-rise radius=10 is a LOCAL operation: a single
connected cls==5 object can end up with a wildly non-uniform `ceiling`/`lone_target` across its own footprint
(observed range at one component: 4064.75 m to 6903.19 m), or several separate little massifs happen to touch by
incidental 8-connectivity. Checking every one of the 5,412+579 near-top pixels found across the proof's violated
components against lib_moat_v1-style per-pixel inspection: EVERY one sits within 1.0 m of its OWN local
`lone_target` (zero exceeding it) -- i.e. every flagged case is several separate, legitimate summits each
correctly at their own (possibly individually raised) target, not a real blow-out.

Field read: the SAME `lone_target` array v41 already loads at `ltgt = F["lone_target"][sw] if "lone_target" in
F.files else None` (near the top of main()) -- this is the array Stage C v25 re-derives post-raise
(`make_uplift_field_v25.py`: `ceiling_new = min(ceiling_old + rise, 8424.0)`, `lone_target` re-derived from it) and
writes into the SAME npz key the baseline (v23/v24-equivalent) field already carries. v43 reads this per PIXEL
instead of taking one `.max()` over the whole component -- no rise is reconstructed, nothing new is read.
"""
import hashlib
from pathlib import Path

SRC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_mountain_lem_v41.py")
OUT = Path(__file__).parent / "l3_mountain_lem_v43.py"
EXPECT_SHA256 = "3955599ce425628ef4d98d5e6378ef4cef80ea80bd89bc1e7f53a80bdf9eefbb"  # the INSTALLED v41, hashed by this builder at proof time

src = SRC.read_text(encoding="utf-8")
orig_sha = hashlib.sha256(src.encode("utf-8")).hexdigest()
print("v41 source sha256:", orig_sha, "bytes:", len(src.encode("utf-8")))
if orig_sha != EXPECT_SHA256:
    raise SystemExit(f"REFUSED: l3_mountain_lem_v41.py sha256 is {orig_sha}, expected {EXPECT_SHA256} -- "
                      f"the installed driver changed since the window proof; re-derive the patch, don't blind-apply it")


def patch(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"REFUSED: anchor for {label!r} matched {n} times (need exactly 1)")
    return text.replace(old, new, 1)


# ---------------------------------------------------------------------------------------------------------------
# P0: docstring changelog entry (prepended before the current top entry, v42's own untaken slot skipped per the
# coordinator: v42 was an abandoned, never-installed design-forcing experiment -- this is v43)
# ---------------------------------------------------------------------------------------------------------------
OLD_P0 = "v39 (2026-10-02, Sonnet 5 builder; R123-4, S1, audit F104): --erod-bands gains a LOCAL per-pixel"
NEW_P0 = '''v43 (2026-10-06, Sonnet 5 builder; follow-up to the D47/R135 window proof, builder_V25PROOF): the
`one_summit_per_lone` GATE ONLY becomes R135-aware -- no terrain/array computation changes (z/dom/zs/z_raw and
every np.save are byte-for-byte what v41 produces; proved by hash + np.array_equal on a window, both flags). The
proof found this gate (not the plan's named `ceiling_zero_exceedance`, which stayed green throughout) turns RED
under the v25 --stamp-base-rise ON field: a connected cls==5 "lone" component can carry a non-uniform
ceiling/lone_target across its own footprint (v25's radius=10 base-rise is local), or merge several separate
little massifs by incidental 8-connectivity, so competing near-top summits legitimately spread > 5 km apart used
to fail outright. v43 keeps the existing single-scalar check (spread_km<=5: `abs(top-tref)>1.0`, bit-identical to
v41) for the ordinary tight-single-peak case, and for spread_km>5 instead checks EVERY near-top (within 0.5 m of
the realized max) pixel against ITS OWN local `lone_target` (the same field key v41 already loads as `ltgt`, which
Stage C v25 re-derives post-raise into -- nothing is read that v41 didn't already read, and no rise is
reconstructed): a tie is legitimate iff every tied pixel sits within the gate's existing 1 m tolerance of its own
target; any pixel still off its own target by more than that still fails the gate. Flag-independent (always
active); on an unraised field the spread>5 branch is never exercised (confirmed empirically: 0 of 7 lones on the
proof's unraised w2 window exceed 5 km spread), so v43 == v41 on every gate and every array for that case too.
v39 (2026-10-02, Sonnet 5 builder; R123-4, S1, audit F104): --erod-bands gains a LOCAL per-pixel'''
src = patch(src, OLD_P0, NEW_P0, "P0 docstring")

# ---------------------------------------------------------------------------------------------------------------
# P1: the one_summit_per_lone gate itself (the ONLY behavioural change in this patch)
# ---------------------------------------------------------------------------------------------------------------
OLD_P1 = '''    summit_bad, summit_list = 0, []
    for i, sll in enumerate(lobj, 1):
        if sll is None:
            continue
        m = (lab_l[sll] == i) & ~prot[sll]
        if m.sum() < 20:
            continue
        zi = z[sll]
        top = float(zi[m].max())
        ty_, tx_ = np.nonzero(m & (zi >= top - 0.5))
        iy_, ix_ = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)
        spread_km = float(np.max(np.hypot(ty_ - iy_, tx_ - ix_))) * step if ty_.size else 0.0
        tref = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())
        if lp_on and 'target_new_exact' in lp_rows.get(i, {}):
            tref = lp_rows[i]['target_new_exact']     # v19: the re-based target (reported old/new)
        bad = spread_km > 5.0 or abs(top - tref) > 1.0
        summit_bad += int(bad)
        if bad:
            summit_list.append(dict(lone=i, y=int(sll[0].start + iy_ + y0w), x=int(sll[1].start + ix_ + x0w), top=round(top, 1),
                                    record=round(float(z_rec[sll][m].max()), 1), spread_km=round(spread_km, 1)))
    g["one_summit_per_lone"] = summit_bad == 0'''
NEW_P1 = '''    summit_bad, summit_list = 0, []
    tref_field43 = ltgt if ltgt is not None else z_rec     # v43 (R135): the SAME field key v41 already loads;
                                                            # Stage C v25 re-derives it post-raise -- read per pixel
    cluster_tie_exempt43 = 0
    for i, sll in enumerate(lobj, 1):
        if sll is None:
            continue
        m = (lab_l[sll] == i) & ~prot[sll]
        if m.sum() < 20:
            continue
        zi = z[sll]
        top = float(zi[m].max())
        near_m43 = m & (zi >= top - 0.5)
        ty_, tx_ = np.nonzero(near_m43)
        iy_, ix_ = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)
        spread_km = float(np.max(np.hypot(ty_ - iy_, tx_ - ix_))) * step if ty_.size else 0.0
        tref = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())
        if lp_on and 'target_new_exact' in lp_rows.get(i, {}):
            tref = lp_rows[i]['target_new_exact']     # v19: the re-based target (reported old/new)
        # v43 (R135-1): a wide spread alone is no longer an automatic failure -- v25's --stamp-base-rise is LOCAL
        # (radius=10 km [PROPOSED]), so one connected cls==5 component can legitimately carry a non-uniform
        # ceiling/lone_target across its own footprint, or merge separate massifs by incidental 8-connectivity.
        # Several distinct near-top summits tied within 0.5 m of each other are NOT a defect if EVERY tied pixel
        # sits within the gate's existing 1 m tolerance of ITS OWN local target (tref_field43, read per pixel, no
        # rise reconstructed); only a tied pixel genuinely off its own target beyond tolerance still fails. The
        # tight-single-peak case (spread_km<=5, the common case) is UNCHANGED -- same two conditions, same
        # precedence as v41, bit-identical result.
        reason43 = None
        if spread_km > 5.0:
            near_top43 = zi[near_m43].astype(np.float64)
            near_tref43 = tref_field43[sll][near_m43].astype(np.float64)
            off_own_target43 = np.abs(near_top43 - near_tref43) > 1.0
            bad = bool(off_own_target43.any())
            reason43 = 'cluster_tie_off_own_target' if bad else 'cluster_tie_at_own_targets'
            if not bad:
                cluster_tie_exempt43 += 1
        else:
            bad = abs(top - tref) > 1.0
            reason43 = 'height_off_target' if bad else 'ok'
        summit_bad += int(bad)
        if bad:
            summit_list.append(dict(lone=i, y=int(sll[0].start + iy_ + y0w), x=int(sll[1].start + ix_ + x0w), top=round(top, 1),
                                    record=round(float(z_rec[sll][m].max()), 1), spread_km=round(spread_km, 1),
                                    target_used_m=round(tref, 1), reason_v43=reason43))
    g["one_summit_per_lone"] = summit_bad == 0
    if cluster_tie_exempt43:
        print('v43 one-summit-per-lone (R135): cluster ties exempted (all tied pixels at their own target):',
              cluster_tie_exempt43, 'still bad:', summit_bad, flush=True)'''
src = patch(src, OLD_P1, NEW_P1, "P1 one_summit_per_lone gate")

# write_text()'s default newline=None would translate every \n to os.linesep (\r\n on Windows); write raw bytes
# instead so v43 matches v41's own LF-only convention exactly and the reported sha256 is the actual file's.
OUT.write_bytes(src.encode("utf-8"))
new_sha = hashlib.sha256(src.encode("utf-8")).hexdigest()
print("wrote", OUT, "sha256:", new_sha, "bytes:", len(src.encode("utf-8")))
print("ALL 2 PATCHES APPLIED EXACTLY ONCE EACH")
