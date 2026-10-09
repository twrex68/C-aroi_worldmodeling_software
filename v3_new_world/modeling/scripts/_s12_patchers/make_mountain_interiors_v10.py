r"""make_mountain_interiors_v10.py (the integrator, 2026-10-03) -- builds l3_mountain_interiors_v10.py from the INSTALLED v9.

v10 = v9 + `--outlet-mode floorfill|valley` (valley = no fill: L = the basin floor, the same graded carve) (+ `--outlet-pace-m-per-km`, default 1.5), audit F116 (D45 follow-up):
  v9's `spill` mode filled a basin to (col - 500 m) -- up to 4.2 km of fill over 907,000 km2 on LP -- and its downstream
  thalweg min(pace, natural - notch) sat 500 m below the ground everywhere, so its stop rule never fired (cuts to 3.3 km,
  one carve 5,824 km long). `floorfill` combines the author's two rules:
    R121-2 / R123-1 set the FILL: the basin rises only to its crest-scaled floor band T_b (floor_target of the p90 of the
      ORIGINAL heights in a --ridge-dilate-km ring around the basin flooded at the col level S), L = min(max(floor, T_b),
      S - 1 m) -- never to the col.
    R117-9 sets the CARVE: a valley through the col with a thalweg FLAT at L to the col, then descending at the pace
      (1.5 m/km) only; carving STOPS at the first path cell past the col whose ORIGINAL height is below the thalweg.
  Every other mode is untouched; without `floorfill` v10 == v9 bit-exact.

Usage: python make_mountain_interiors_v10.py --src <SC>\l3_mountain_interiors_v9.py --out <dir>\l3_mountain_interiors_v10.py [--check]
"""
import argparse, hashlib, sys
from pathlib import Path

SRC_SHA = "96c264d3ee29909698df556e15981d270dd362eb6cb815e1b175cb0321b72a42"

REPL = [
    # 1. header + version
    ('r"""l3_mountain_interiors_v9.py (Builder I9, 2026-10-03) -- v8 + two precise fixes (the integrator\'s',
     'r"""l3_mountain_interiors_v10.py (the integrator, 2026-10-03) -- v9 + --outlet-mode floorfill (audit F116): the basin\n'
     'fills only to its R123-1 crest-scaled floor band (never to the col), and a graded valley (pace --outlet-pace-m-per-km)\n'
     'crosses the col and stops where the original ground falls below it. Without floorfill => v9 bit-exact.\n\n'
     'l3_mountain_interiors_v9.py (Builder I9, 2026-10-03) -- v8 + two precise fixes (the integrator\'s', 1),
    ('VERSION = "l3_mountain_interiors_v9"', 'VERSION = "l3_mountain_interiors_v10"', 1),
    # 2. the fill level
    ('''        L = max(floor_, S - args.outlet_max_notch_m)
        col_y, col_x = path_[k_col]
''',
     '''        T_b = None
        if args.outlet_mode in ("floorfill", "valley"):
            # [v10] R121-2 / R123-1 set the FILL: the basin's crest-scaled floor band, never the col
            reg_src = (Zorigc_ < S) & landc_ & ~exemptc_
            lab_r, _n_r = ndimage.label(reg_src, structure=np.ones((3, 3), bool))
            s_lab = int(lab_r[path_[0][0], path_[0][1]])
            if s_lab > 0:
                reg_ = lab_r == s_lab
                ring_ = (ndimage.binary_dilation(reg_, iterations=max(1, int(round(args.ridge_dilate_km / med_km))))
                         & ~reg_ & landc_)
                rim_p = float(np.percentile(Zorigc_[ring_], args.ridge_pct)) if ring_.any() else S
            else:
                rim_p = S
            T_b = float(floor_target(rim_p, args.floor_lo, args.floor_hi, args.ridge_lo, args.ridge_hi))
            # [v10] valley: fill only where needed so the cut through the col is at most --outlet-max-notch-m
            L = max(floor_, S - args.outlet_max_notch_m) if args.outlet_mode == "valley" else min(max(floor_, T_b), S - 1.0)
        else:
            L = max(floor_, S - args.outlet_max_notch_m)
        col_y, col_x = path_[k_col]
''', 1),
    # 3. the downstream thalweg
    ('''            pace_line = L - 2.0 * dist_km
            natural_shifted = orig_h[k] - (S - L)
            thal_s[k] = min(pace_line, natural_shifted)
''',
     '''            if args.outlet_mode in ("floorfill", "valley"):
                thal_s[k] = max(L - float(args.outlet_pace) * dist_km, orig_h[-1])   # [v10] pace line, never below the target
                continue
            pace_line = L - 2.0 * dist_km
            natural_shifted = orig_h[k] - (S - L)
            thal_s[k] = min(pace_line, natural_shifted)
''', 1),
    # 3b. the stop rule: for floorfill/valley the carve stops where the original ground meets the thalweg (<=), so a
    #     thalweg held at the target level (the coast) stops at the coast
    ('''            if orig_h[k] < thal_s[k]:
''',
     '''            if orig_h[k] < thal_s[k] or (args.outlet_mode in ("floorfill", "valley") and orig_h[k] <= thal_s[k]):
''', 1),
    # 4. report the floor band per basin
    ('''        info = dict(S_m=round(S, 1), L_m=round(L, 1), col_yx=[int(col_y), int(col_x)],''',
     '''        info = dict(S_m=round(S, 1), L_m=round(L, 1), col_yx=[int(col_y), int(col_x)],
                   T_b_m=(round(T_b, 1) if T_b is not None else None),''', 1),
    # 5. the two dispatch points
    ('''        if args.outlet_mode == "spill":
            exemptc = exempt[ya:yb, xa:xb]''',
     '''        if args.outlet_mode in ("spill", "floorfill", "valley"):
            exemptc = exempt[ya:yb, xa:xb]''', 1),
    ('''    if args.outlet_mode == "spill":
        # [v9] the sheet-wide spill/notch summary''',
     '''    if args.outlet_mode in ("spill", "floorfill", "valley"):
        # [v9] the sheet-wide spill/notch summary''', 1),
    # 6. arguments
    ('''    ap.add_argument("--outlet-mode", choices=["linear", "spill"], default="linear",''',
     '''    ap.add_argument("--outlet-pace-m-per-km", dest="outlet_pace", type=float, default=1.5,
                    help="[v10] --outlet-mode floorfill: the valley thalweg's descent downstream of the col (m per km)")
    ap.add_argument("--outlet-mode", choices=["linear", "spill", "floorfill", "valley"], default="linear",''', 1),
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    raw = Path(a.src).read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SRC_SHA:
        raise SystemExit(f"REFUSED: source sha {sha} != {SRC_SHA}")
    t = raw.decode("utf-8")
    for old, new, n_exp in REPL:
        n = t.count(old)
        if n != n_exp:
            raise SystemExit(f"ANCHOR matched {n} times (need {n_exp}): {old[:80]!r}")
        t = t.replace(old, new)
    out = t.encode("utf-8")
    osha = hashlib.sha256(out).hexdigest()
    op = Path(a.out)
    if a.check:
        cur = op.read_bytes() if op.exists() else b""
        print("src", sha, "out", osha, "identical" if cur == out else "DIFFERS from on-disk")
        return
    if op.exists():
        raise SystemExit(f"REFUSED: {op} exists")
    op.write_bytes(out)
    print("src", sha, "out", osha)

if __name__ == "__main__":
    main()
