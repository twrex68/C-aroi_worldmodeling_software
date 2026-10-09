r"""make_mountain_lem_v40.py (the integrator, 2026-10-03) -- builds l3_mountain_lem_v40.py from the INSTALLED v39.

v40 = v39 + ONE default-off flag, --ftp-guard (audit F123). The ET medium pilot (`20261003_m1`) turned two Stage D gates red that
were green before: ceiling_zero_exceedance and lone_no_spike_crater_moat. v38's --fit-texture-preserve runs AFTER the soft
ceiling, the lone shaping and the pass ramps and replaces z on upland types 1/2 with lp_fit + hp_raw * amp ratio, so it can lift
cells over their ceiling and reshape lones. --ftp-guard: the FTP mask leaves out protected cells, lones (partition class 5,
dilated 3 px) and pass cells (classes 7 and 9), and the re-fitted cells are clamped to their ceiling where it is finite. The tile
signature is unchanged (post-model), so a sheet's grown tiles are reused. Without the flag v40 == v39 bit-exact.

Usage: python make_mountain_lem_v40.py --src <SC>\l3_mountain_lem_v39.py --out <SC>\l3_mountain_lem_v40.py [--check]
"""
import argparse, hashlib
from pathlib import Path

SRC_SHA = "c1ef2309ba796ff530a99e2ab34ae3c586f5f939c5cb716f9c31b5fe70ffb082"

REPL = [
    ('''        ftp_mask = (dom & np.isin(upl, np.array(ftp_cfg['types']))) if upl is not None else dom.copy()
''',
     '''        ftp_mask = (dom & np.isin(upl, np.array(ftp_cfg['types']))) if upl is not None else dom.copy()
        ftp_guard_px40 = None
        if getattr(a, "ftp_guard", False):
            # v40 (F123): never re-texture protected cells, lones (+3 px) or passes; the result is clamped to the ceiling below
            keep40 = prot.astype(bool) | ndimage.binary_dilation(cls == 5, iterations=3) | np.isin(cls, (7, 9))
            ftp_guard_px40 = int((ftp_mask & keep40).sum())
            ftp_mask = ftp_mask & ~keep40
''', 1),
    ('''            z = np.where(ftp_mask, z_tp.astype(np.float32), z).astype(np.float32)
''',
     '''            z = np.where(ftp_mask, z_tp.astype(np.float32), z).astype(np.float32)
            if getattr(a, "ftp_guard", False):
                fin40 = ftp_mask & np.isfinite(ceil)
                over40 = fin40 & (z > ceil.astype(np.float32))
                z = np.where(over40, ceil.astype(np.float32), z).astype(np.float32)
                ftp_guard_px40 = dict(excluded_px=ftp_guard_px40, clamped_to_ceiling_px=int(over40.sum()))
''', 1),
    ('''            ftp_rep = dict(cfg=dict(env=ftp_cfg['env'], types=list(ftp_cfg['types'])), px=int(ftp_mask.sum()),''',
     '''            ftp_rep = dict(cfg=dict(env=ftp_cfg['env'], types=list(ftp_cfg['types'])), px=int(ftp_mask.sum()), guard_v40=ftp_guard_px40,''', 1),
    ('''    ap.add_argument("--fit-texture-preserve",''',
     '''    ap.add_argument("--ftp-guard", action="store_true", help="v40 (F123): with --fit-texture-preserve, leave protected cells, lones (+3 px) and passes untouched and clamp the re-fitted cells to their ceiling (off = v39)")
    ap.add_argument("--fit-texture-preserve",''', 1),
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
    t = t.replace('VERSION = "l3_mountain_lem_v39"', 'VERSION = "l3_mountain_lem_v40"') if 'VERSION = "l3_mountain_lem_v39"' in t else t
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
