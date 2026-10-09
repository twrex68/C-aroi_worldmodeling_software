#!/usr/bin/env python3
r"""make_seam_grade_v6.py (Builder C2, 2026-10-02) -- ONE patcher: l3_seam_grade_v5.py -> l3_seam_grade_v6.py.

Adds THREE default-off options; with all off the output is BIT-EXACT to v5 (proven by test_seam_v6_null.py):

  --plateau-core-guard FRAC   R121-3 / ADQ-138 (a). The seam ramp's INWARD reach into a plateau is a = (a/w) x w, and
                              the plateau edge is also lowered within band0 = TOP_FRAC x w0. v5 clips a/w to
                              [TOP_FRAC, shift_max], so a/w can never fall below 1/3; even at 1/3 the inward reach is
                              w/3, which on a w=100 km ramp is 33 km = 118% of a 28 km plateau (Worker MI's test
                              measured a/w and expected 0.112, but a/w is the wrong lever). v6 instead caps the ramp
                              WIDTH (w and w0) per guarded plateau unit so that BOTH a = (a/w) x w AND band0 =
                              TOP_FRAC x w0 take at most FRAC of the plateau's local width; a/w stays >= 1/3 (the ramp
                              just gets narrower and sharper -- R121-3 "the rest of that edge stays sharp within the
                              R106-2 15%"). The per-unit width and max-ramp are written to <slug>_plateau_width_cap.json
                              so Worker B's Stage C --support-taper is bounded by the SAME rule (R121-3). 0 = off = v5.
  --range-apron FRAC          ADQ-137 (a). A modest range-front apron: sets --apron-frac for the FRONT_CLASSES path
                              (0.30-0.35 recommended; the existing, tested apron mechanism; D34's Polnaria range circles
                              read as margin and take the same foothill apron). None = leave --apron-frac as given (v5).
  --join-destripe             Worker B's spec (RUNBOOK_comb_repair_v1 3c). Where the apron/seam foot meets the plain,
                              the v5 foot line is a raster-seeded lobed envelope (W_VAR x crop_noise). v6 replaces it
                              with a slope-FOLLOWING perturbation: the same seeded noise, smoothed ALONG the local
                              terrain gradient (a structure-tensor orientation per crop), so the foot line undulates
                              along drainage/slope instead of along the raster axes. [PROPOSED] -- Worker B validates
                              the comb/axis-lock reduction with cearoi_comb_metrics_v1 before rollout. Off = v5 exact.

Installability (the brief's defect 5): v5 has no sys.path set-up and PROJECT = parents[3], so it cannot run from a
workspace path. v6 adds a CEAROI_PROJECT-aware scripts path (so the cearoi_* imports resolve) and makes PROJECT honour
CEAROI_PROJECT (QA v4 convention). Installed under scripts/ it is unchanged in behaviour.

Run:  python make_seam_grade_v6.py            # writes l3_seam_grade_v6.py in THIS workspace (never under scripts/)
      python make_seam_grade_v6.py --check    # also proves the null path (via test_seam_v6_null.py)
"""
from pathlib import Path
import hashlib, os, sys, subprocess

SRC = Path(os.environ.get("CEAROI_PROJECT",
           r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")) / \
      "v3_new_world/modeling/scripts/l3_seam_grade_v5.py"
OUT = Path(__file__).resolve().parent / "l3_seam_grade_v6.py"

REPL = []

# 1) version header -------------------------------------------------------------------------------------------------
REPL.append((
'''#!/usr/bin/env python3
"""
l3_seam_grade_v5.py (2026-10-01, agent_K; Stage H) -- v4 +''',
'''#!/usr/bin/env python3
"""
l3_seam_grade_v6.py (Builder C2, 2026-10-02) -- v5 + THREE default-off blocks: (1) --plateau-core-guard FRAC
(R121-3 / ADQ-138 a): cap the ramp WIDTH per guarded plateau unit so the inward reach a = (a/w) x w AND the lowering
band TOP_FRAC x w0 each take at most FRAC of the plateau's local width (a/w stays >= 1/3; the per-unit cap is written
for B's --support-taper). (2) --range-apron FRAC (ADQ-137 a): a modest range-front apron via --apron-frac (D34's
Polnaria circles take the same foothill apron). (3) --join-destripe (Worker B): a slope-following foot line replacing
the raster-seeded lobed envelope. All off (guard 0, apron None, no join-destripe) => v5 BIT-EXACT. Installable from a
workspace path via CEAROI_PROJECT.
l3_seam_grade_v5.py (2026-10-01, agent_K; Stage H) -- v4 +'''))

# 2) installability: scripts path + CEAROI_PROJECT, inserted before the cearoi_* imports ----------------------------
REPL.append((
'''import cearoi_erosion_v6 as E5''',
'''# ---- Builder C2: make the cearoi_* imports resolve from a workspace path (CEAROI_PROJECT honoured; QA v4 convention)
_CEAROI_ROOT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))
_CEAROI_SCRIPTS = _CEAROI_ROOT / "v3_new_world/modeling/scripts"
if str(_CEAROI_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_CEAROI_SCRIPTS))
import cearoi_erosion_v6 as E5'''))

# 2b) PROJECT honours CEAROI_PROJECT --------------------------------------------------------------------------------
REPL.append((
'''PROJECT = Path(__file__).resolve().parents[3]''',
'''PROJECT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))   # C2: overridable'''))

# 2c) ensure `sys` is imported at module top (v5 imports os but may not import sys at top-level) ---------------------
REPL.append((
'''import os
import shutil''',
'''import os
import sys
import shutil'''))

# 3) the plateau-guard helpers + the join-destripe global + helper, before grade_cluster's def ----------------------
REPL.append((
'''def grade_cluster(z, z_in, U, ucls, cc, land, frozen, ceil, S, inc, kmask_full, Dcell, Ucell, ya, yb, xa, xb, dy, dx, slug, ci, apron_frac=None,''',
'''# ---- Builder C2 (R121-3 / ADQ-138 a): the plateau-core guard + (Worker B) the join-destripe helpers --------------
_MI_WIDTH_CACHE = {}
_MI_PLATEAU_CLASSES = (C_ISLPLAT, C_CANYON, C_RPLAT)   # the graded plateau classes guarded (lone stamps are frozen)
_MI_JD = {"on": False, "smooth_km": 6.0}               # --join-destripe state (read inside grade_cluster w/o a sig change)


def _mi_unit_width_km(U, u, dy, dx):
    """A plateau unit's local width in km: 2 x the 75th percentile of its inward distance transform (a padded crop)."""
    if u in _MI_WIDTH_CACHE:
        return _MI_WIDTH_CACHE[u]
    m = (U == u)
    ys, xs = np.where(m)
    if ys.size == 0:
        _MI_WIDTH_CACHE[u] = 0.0
        return 0.0
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1
    sub = np.pad(m[y0:y1, x0:x1], 1)   # a False border so the EDT measures distance to the unit's own edge
    edt = ndimage.distance_transform_edt(sub, sampling=(dy, dx))
    w = 2.0 * float(np.percentile(edt[sub], 75))
    _MI_WIDTH_CACHE[u] = w
    return w


def _mi_join_destripe_noise(base, zc, dy, dx, smooth_km):
    """Worker B --join-destripe: turn the raster-seeded foot-line noise into a slope-FOLLOWING one. The crop's terrain
    gradient (of a low-passed z) gives a dominant orientation; the noise is smoothed MORE along that orientation than
    across it, so the foot line undulates along slope/drainage, not along the raster axes. Amplitude (std) is kept, so
    the foot stays as irregular -- only its ORIENTATION is decorrelated from the grid."""
    zl = ndimage.gaussian_filter(np.asarray(zc, np.float64), (max(1.0, smooth_km / dy), max(1.0, smooth_km / dx)), mode="nearest")
    gy, gx = np.gradient(zl, dy, dx)
    # the crop's dominant slope orientation (structure-tensor principal axis)
    Jyy = float(np.mean(gy * gy)); Jxx = float(np.mean(gx * gx)); Jxy = float(np.mean(gy * gx))
    theta = 0.5 * np.arctan2(2.0 * Jxy, (Jyy - Jxx + 1e-12))     # the along-slope axis angle (y,x convention)
    sa, sc = abs(np.sin(theta)), abs(np.cos(theta))
    sig_y = (1.0 + 2.5 * sa) * (smooth_km / dy)                  # elongate the smoothing along the slope axis
    sig_x = (1.0 + 2.5 * sc) * (smooth_km / dx)
    out = ndimage.gaussian_filter(np.asarray(base, np.float64), (max(0.5, sig_y), max(0.5, sig_x)), mode="nearest")
    s0 = float(np.std(base)); s1 = float(np.std(out))
    if s1 > 1e-9:
        out = out * (s0 / s1)                                   # restore the original amplitude (irregularity kept)
    return out.astype(base.dtype if hasattr(base, "dtype") else np.float64)
# -------------------------------------------------------------------------------------------------------------------


def grade_cluster(z, z_in, U, ucls, cc, land, frozen, ceil, S, inc, kmask_full, Dcell, Ucell, ya, yb, xa, xb, dy, dx, slug, ci, apron_frac=None,'''))

# 4) --join-destripe at the foot-line (gated; v5 exact when off) ----------------------------------------------------
REPL.append((
'''    wn = wn * (1.0 + W_VAR * crop_noise(sh, dy, dx, slug, "front", int(ya), int(xa)))   # an irregular foot line''',
'''    _jd = crop_noise(sh, dy, dx, slug, "front", int(ya), int(xa))
    if _MI_JD["on"]:                                   # Worker B --join-destripe: a slope-following foot line (not raster lobes)
        _jd = _mi_join_destripe_noise(_jd, z[ya:yb, xa:xb], dy, dx, _MI_JD["smooth_km"])
    wn = wn * (1.0 + W_VAR * _jd)   # an irregular foot line'''))

# 5) CLI args after --shift-max -------------------------------------------------------------------------------------
REPL.append((
'''    ap.add_argument("--shift-max", type=float, default=SHIFT_MAX, help="v3: the ramp shifts inward at most to a = shift_max x w (0.3333 = v2's fixed placement)")''',
'''    ap.add_argument("--shift-max", type=float, default=SHIFT_MAX, help="v3: the ramp shifts inward at most to a = shift_max x w (0.3333 = v2's fixed placement)")
    ap.add_argument("--plateau-core-guard", type=float, default=0.0, help="C2 (R121-3 / ADQ-138 a): the ramp's inward reach and lowering band each take at most this fraction of a plateau's local width (caps the ramp WIDTH; 0 = off = v5 exact). Also the bound for B's --support-taper.")
    ap.add_argument("--plateau-guard-smooth-km", type=float, default=6.0, help="C2: smoothing scale for the guarded ramp width along the seam (keeps the narrowed ramp continuous)")
    ap.add_argument("--range-apron", type=float, default=None, help="C2 (ADQ-137 a): a modest range-front apron; sets --apron-frac (0.30-0.35 recommended; D34 Polnaria circles included). None = leave --apron-frac as given (v5).")
    ap.add_argument("--join-destripe", action="store_true", help="C2/Worker B: replace the raster-seeded lobed foot line with a slope-following one (comb repair; v5 exact when off)")
    ap.add_argument("--join-destripe-smooth-km", type=float, default=6.0, help="C2: the slope-following smoothing scale for --join-destripe")'''))

# 6) wire --range-apron and --join-destripe right after parse_args --------------------------------------------------
REPL.append((
'''    a = ap.parse_args()''',
'''    a = ap.parse_args()
    if getattr(a, "range_apron", None) is not None:   # C2 (ADQ-137 a): the modest range-front apron via the existing path
        a.apron_frac = a.range_apron
    _MI_JD["on"] = bool(getattr(a, "join_destripe", False))   # C2/Worker B: the slope-following foot line
    _MI_JD["smooth_km"] = float(getattr(a, "join_destripe_smooth_km", 6.0))'''))

# 7) plateau-core guard: cap the ramp width per guarded plateau unit (after a_s / w_s are set) ----------------------
REPL.append((
'''            S["w_s"][gi] = wr_; S["a_s"][gi] = af_
            w_s = S["w_s"][gi]''',
'''            S["w_s"][gi] = wr_; S["a_s"][gi] = af_
            # C2 plateau-core guard (R121-3 / ADQ-138 a): cap the ramp WIDTH so a = (a/w) x w AND band0 = TOP_FRAC x w0
            # each take at most guard x the plateau's local width (a/w kept >= 1/3; the ramp just narrows -- sharper edge)
            if getattr(a, "plateau_core_guard", 0.0) and int(ucls[u]) in _MI_PLATEAU_CLASSES:
                _wkm = _mi_unit_width_km(U, int(u), dy, dx)
                if _wkm > 0.0:
                    _wcap = a.plateau_core_guard * _wkm / np.maximum(af_, TOP_FRAC)
                    _wcap = np.maximum(_wcap, wmin)
                    _wnew = np.minimum(S["w_s"][gi], _wcap)
                    _wnew = np.maximum(_wnew, smooth_on_seam(_wnew, ys[gi] - ya_, xs[gi] - xa_, sh_, (a.plateau_guard_smooth_km / dy, a.plateau_guard_smooth_km / dx)))
                    _wnew = np.minimum(_wnew, S["w_s"][gi])
                    S["w_s"][gi] = _wnew
                    S["w0_s"][gi] = np.minimum(S["w0_s"][gi], np.maximum(_wnew, wmin))
                    _MI_GUARD_ROWS.append(dict(unit=int(u), cls=CLASS_NAME[int(ucls[u])], sub=int(usub[u]),
                                               plateau_width_km=round(float(_wkm), 2),
                                               max_ramp_inward_km=round(float(a.plateau_core_guard * _wkm), 2),
                                               w_p50_before_after=[round(float(np.median(wr_)), 2), round(float(np.median(_wnew)), 2)],
                                               a_inward_p50_km=round(float(np.median(af_ * _wnew)), 2)))
            w_s = S["w_s"][gi]'''))

# 7b) declare the guard-rows accumulator near the other *_rows lists -------------------------------------------------
REPL.append((
'''    gsel = np.nonzero(S["graded"])[0]''',
'''    gsel = np.nonzero(S["graded"])[0]
    _MI_GUARD_ROWS = []   # C2 plateau-core guard: per-unit width caps (also written for B's --support-taper)'''))

# 8) write the per-plateau width-cap JSON (for Worker B's --support-taper, R121-3) ----------------------------------
REPL.append((
'''    (out / "seam_grade_report.json").write_text(json.dumps(rep, indent=1, default=enc), encoding="utf-8")''',
'''    (out / "seam_grade_report.json").write_text(json.dumps(rep, indent=1, default=enc), encoding="utf-8")
    if getattr(a, "plateau_core_guard", 0.0):   # C2 (R121-3): the per-plateau width cap, to bound B's --support-taper
        (out / f"{slug}_plateau_width_cap.json").write_text(json.dumps(dict(
            slug=slug, plateau_core_guard=a.plateau_core_guard, rule="ramp inward reach a and band0 <= guard x plateau width",
            units=_MI_GUARD_ROWS), indent=1, default=enc), encoding="utf-8")'''))


def main():
    txt = SRC.read_text(encoding="utf-8")
    for i, (old, new) in enumerate(REPL, 1):
        c = txt.count(old)
        if c != 1:
            raise SystemExit(f"ANCHOR {i} matched {c} times (need exactly 1); aborting, no file written.")
        txt = txt.replace(old, new)
    OUT.write_text(txt, encoding="utf-8")
    print("WROTE", OUT)
    print("src sha256", hashlib.sha256(SRC.read_bytes()).hexdigest())
    print("out sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
    print("anchors applied:", len(REPL))
    if "--check" in sys.argv:
        t = Path(__file__).resolve().parent / "test_seam_v6_null.py"
        if t.exists():
            print("--- null proof ---")
            subprocess.run([sys.executable, str(t)], check=True)


if __name__ == "__main__":
    main()
