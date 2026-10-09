r"""make_mountain_lem_v41.py (the integrator, 2026-10-03) -- builds l3_mountain_lem_v41.py from the INSTALLED v40.

v41 = v40 + the --erod-bands SET key 'norm=1' (audit F123). v38's erodibility bands multiply K by exp(kvar * band) with a
unit-variance band: median 1 but MEAN ~ exp(kvar^2/2) = 1.50 at kvar 0.9, so banded ground erodes ~50% faster on average. On
the ET medium pilot the range mean fell 2,380 -> 2,061 m (-13%) while the range p99 (the fitted ceiling) held. 'norm=1' divides
the multiplier by its own mean over the band mask, so the bands vary erodibility without changing it on average. The key
enters the tile signature only when given (strike=local passes the whole cfg; the domain path gains it explicitly), so without
it v41 == v40 bit-exact and old checkpoints stay valid.

Usage: python make_mountain_lem_v41.py --src <SC>\l3_mountain_lem_v40.py --out <SC>\l3_mountain_lem_v41.py [--check]
"""
import argparse, hashlib
from pathlib import Path

SRC_SHA = "e088e63f48f93ef4db909c90145e2e34b8961fdc1d4781c992eba616f91ea508"

REPL = [
    ('''            eb_sig_cfg = dict(rel=eb_cfg['rel'], along=eb_cfg['along'], across=eb_cfg['across'])   # v39: domain path's signature text == v38's exactly
        km = (np.asarray(km, np.float32) * eb_mult).astype(np.float32)
''',
     '''            eb_sig_cfg = dict(rel=eb_cfg['rel'], along=eb_cfg['along'], across=eb_cfg['across'])   # v39: domain path's signature text == v38's exactly
            if 'norm' in eb_cfg:
                eb_sig_cfg = dict(eb_sig_cfg, norm=eb_cfg['norm'])                                   # v41: the norm key enters the signature
        if float(eb_cfg.get('norm', 0.0)) > 0 and eb_mask.any():
            # v41 (F123): the multiplier's mean over the band mask is ~exp(kvar^2/2) (1.50 at kvar 0.9); divide it out
            eb_mean41 = float(np.asarray(eb_mult, np.float64)[eb_mask].mean())
            eb_mult = np.where(eb_mask, eb_mult / np.float32(eb_mean41), eb_mult).astype(np.float32)
            eb_rep = dict(eb_rep, norm_v41=dict(mean_before=round(eb_mean41, 4),
                                                mean_after=round(float(np.asarray(eb_mult, np.float64)[eb_mask].mean()), 4)))
        km = (np.asarray(km, np.float32) * eb_mult).astype(np.float32)
''', 1),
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
