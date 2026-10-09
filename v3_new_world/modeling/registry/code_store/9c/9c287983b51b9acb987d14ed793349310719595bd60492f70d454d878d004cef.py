#!/usr/bin/env python3
"""
make_mountain_lem_v23.py -- driver v23 = v22 + F46: a PLATEAU lone that is LOWERED to its target takes a multiplicative
fit about its edge level (inside --lone-prominence only; the flag off stays bit-exact with v22 / v20).

Why (2026-09-26 19:55, the composition check of v22 on ET window y2950 x3000 400x400): lone 25 (23 px, target 571.9 m)
grows to 741 m in the raw tiles; the v12 additive plateau-lone correction  z += (top - ach) * q^1.5  was made for
RAISING a lone (nil at its edge, exact at the summit). When the raw summit exceeds the target and the edge level is
high, interior cells land ABOVE the target; the final ceiling clamp (the lone's ceiling is its target) then flattens
them into a mesa of tied tops 5.6 km across -> the one-summit gate red. Under v20 the cone loop happened to rebuild
this lone (its prominence failed); under v21's region fit its prominence passes, no cone runs, and the mesa stays.

    python make_mountain_lem_v23.py [--src scripts/l3_mountain_lem_v22.py] [--out scripts/l3_mountain_lem_v23.py]
"""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

REPL = [
    # 1. the counter, beside the v8 secondary-top counter
    ("    n_sec = 0\n",
     "    n_sec = 0\n"
     "    n_low23 = [0]      # v23 (F46): plateau lones lowered to their target by the multiplicative fit\n"),
    # 2. the plateau path of lone_fit
    ("        if plat_:   # v12: a plateau lone: additive summit correction, nil at its footprint edge, exact at the summit\n"
     "            ed_ = m & ~ndimage.binary_erosion(m)\n"
     "            bl = float(np.median(zi[ed_])) if ed_.any() else float(zi[m].min()); ach = float(zi[m].max())\n"
     "            q_ = np.clip((zi[m] - bl) / max(ach - bl, 1.0), 0.0, 1.0)\n"
     "            zi[m] = zi[m] + (top - ach) * q_ ** 1.5\n"
     "            bl = ach = 0.0     # no multiplicative rescale below\n",
     "        if plat_:   # v12: a plateau lone: additive summit correction, nil at its footprint edge, exact at the summit\n"
     "            ed_ = m & ~ndimage.binary_erosion(m)\n"
     "            bl = float(np.median(zi[ed_])) if ed_.any() else float(zi[m].min()); ach = float(zi[m].max())\n"
     "            if lp_on and top < ach - 0.5 and ach - bl > 1.0:\n"
     "                # v23 (F46): LOWERED to its target -> a multiplicative fit about the edge level (the additive form\n"
     "                # below, made for raising, lifts interior cells above the target when the raw summit exceeds it;\n"
     "                # the ceiling clamp then flattens them into a mesa of tied tops: ET lone 25 on the v22 check)\n"
     "                r23_ = (top - bl) / (ach - bl)\n"
     "                zi[m] = np.where(zi[m] > bl, bl + (zi[m] - bl) * r23_, zi[m])\n"
     "                n_low23[0] += 1\n"
     "            else:\n"
     "                q_ = np.clip((zi[m] - bl) / max(ach - bl, 1.0), 0.0, 1.0)\n"
     "                zi[m] = zi[m] + (top - ach) * q_ ** 1.5\n"
     "            bl = ach = 0.0     # no multiplicative rescale below\n"),
    # 3. the report
    ("lone_secondary_tops_lowered=n_sec,",
     "lone_secondary_tops_lowered=n_sec, plateau_lone_lowered_v23=n_low23[0],"),
    # 4. the head docstring
    ("\"\"\"\n",
     "\"\"\"\nv23 (2026-09-26, F46): a plateau lone LOWERED to its target takes a multiplicative fit about its edge level\n"
     "(inside --lone-prominence; the additive v12 form stays for raising). Flag off == v22 == v20 bit-exact.\n"),
]


def build(src_text):
    out = src_text
    for old, new in REPL:
        n = out.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:70]!r}"
        out = out.replace(old, new, 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v22.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v23.py"))
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    assert not out.exists(), f"refusing to overwrite {out}"
    text = src.read_text(encoding="utf-8")
    # the docstring anchor: only the FIRST occurrence is the head; guard it
    assert text.lstrip().startswith("#!") or text.lstrip().startswith('"""'), "unexpected head"
    head_end = text.find('"""\n')
    assert head_end >= 0 and head_end < 200, "the head docstring is not where expected"
    body = build(text[head_end + 4:]) if False else None  # (unused: the docstring replacement is applied on the full text below)
    out_text = text
    # apply replacements 1-3 anywhere (unique), replacement 4 on the head only
    for old, new in REPL[:3]:
        n = out_text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:70]!r}"
        out_text = out_text.replace(old, new, 1)
    old4, new4 = REPL[3]
    idx = out_text.find(old4)
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    out_text = out_text[:idx] + new4 + out_text[idx + len(old4):]
    out.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"wrote {out} from {src}")


if __name__ == "__main__":
    main()
