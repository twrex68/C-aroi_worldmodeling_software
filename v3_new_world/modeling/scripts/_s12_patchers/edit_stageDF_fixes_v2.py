"""S12 in-development edit (second scratch window test, before any tracked run):
D (l3_mountain_lem_v6): the linear rescales act on the growth ABOVE the base only (cells eroded below the component base
   were being pushed further down by r > 1: a lone at 1,010 m reached -81 m); domain cells never below min(start, 1 m).
F (l3_plains_stage_v1): (1) the quiet-class trunk depth is capped at QUIET_CAP_MULT x the partition cap AFTER the B lever
   (the pilot's plain windows never reached the cap; plains in mountain districts took 270 m trunk valleys);
   (2) the soft conservation iterates (aligned 64-km blocks, bilinear correction, up to 8 passes) -- the single
   sigma-1-block smoothing diluted isolated block deficits (a -164 m plains block survived)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]


def up(zexpr, base, r):
    return f"{base} + np.maximum({zexpr} - {base}, 0.0) * {r} + np.minimum({zexpr} - {base}, 0.0)"


D_REP = [
    ("            zi[m] = bl + (zi[m] - bl) * r\n",
     f"            zi[m] = {up('zi[m]', 'bl', 'r')}\n"),
    ("        zi[m] = bl + (zi[m] - bl) * r\n",
     f"        zi[m] = {up('zi[m]', 'bl', 'r')}\n"),
    ("        zz[marg] = zs[marg] + (zz[marg] - zs[marg]) * rn\n",
     f"        zz[marg] = {up('zz[marg]', 'zs[marg]', 'rn')}\n"),
    ("            zi[m] = bl + (zi[m] - bl) * float(np.clip((top - bl) / (ach - bl), 0.2, 5.0))\n",
     f"            rl = float(np.clip((top - bl) / (ach - bl), 0.2, 5.0))\n            zi[m] = {up('zi[m]', 'bl', 'rl')}\n"),
    ("    z[~dom] = zs[~dom]\n",
     "    z[~dom] = zs[~dom]\n    z[dom] = np.maximum(z[dom], np.minimum(zs[dom], 1.0))\n"),
]

F_REP = [
    ("V13_FADE_PX = 12 ",
     "QUIET_CAP_MULT = 2.0        # quiet-class trunk depth cap after B = 2 x the partition cap (plains 180 m)\nV13_FADE_PX = 12 "),
    ('    fields["depth"] = np.where(qm, fields["depth"] * PLAINS_B, fields["depth"])\n',
     '    fields["depth"] = np.where(qm, np.minimum(fields["depth"] * PLAINS_B, QUIET_CAP_MULT * capd), fields["depth"])\n'),
    ('''    mean_b = np.where(C > 0, S / np.maximum(C, 1), 0.0)
    before = float(np.abs(mean_b).max())
    mean_b = np.sign(mean_b) * np.maximum(np.abs(mean_b) - CONSERVE_T_M, 0.0)
    sm = ndimage.gaussian_filter(mean_b, 1.0)
    yy = (np.arange(H) + 0.5) / b - 0.5; xx = (np.arange(W) + 0.5) / b - 0.5
    corr = np.empty((H, W), np.float32)
    for r0 in range(0, H, 512):                         # bilinear, row blocks (no whole-sheet zoom)
        Y, X = np.meshgrid(yy[r0:r0 + 512], xx, indexing="ij")
        corr[r0:r0 + 512] = ndimage.map_coordinates(sm, [Y, X], order=1, mode="nearest")
    out = np.where(protect, z.astype(np.float64), z.astype(np.float64) - corr)
    return out.astype(np.float32), before
''', '''    mean_b = np.where(C > 0, S / np.maximum(C, 1), 0.0)
    before = float(np.abs(mean_b).max())
    yy = (np.arange(H) + 0.5) / b - 0.5; xx = (np.arange(W) + 0.5) / b - 0.5
    out = z.astype(np.float64)
    free = ~protect
    for it in range(8):                                 # v1: iterate (the sigma-1 smoothing diluted isolated deficits)
        ex = np.sign(mean_b) * np.maximum(np.abs(mean_b) - CONSERVE_T_M, 0.0)
        if np.abs(ex).max() < 1.0:
            break
        for r0 in range(0, H, 512):                     # bilinear block-centre correction, row blocks
            Y, X = np.meshgrid(yy[r0:r0 + 512], xx, indexing="ij")
            corr = ndimage.map_coordinates(ex, [Y, X], order=1, mode="nearest")
            sub = out[r0:r0 + 512]; fr = free[r0:r0 + 512]
            sub[fr] -= corr[fr]
        dz = np.zeros((hb * b, wb * b)); dz[:H, :W] = np.where(protect, 0.0, out - z0)
        S = dz.reshape(hb, b, wb, b).sum(axis=(1, 3)); del dz
        mean_b = np.where(C > 0, S / np.maximum(C, 1), 0.0)
    return out.astype(np.float32), before
'''),
]

for name, reps in (("l3_mountain_lem_v6.py", D_REP), ("l3_plains_stage_v1.py", F_REP)):
    p = S / name
    s = p.read_text(encoding="utf-8")
    for a, b in reps:
        assert s.count(a) == 1, (name, a[:80])
        s = s.replace(a, b, 1)
    p.write_text(s, encoding="utf-8")
    print(name, "edited")
