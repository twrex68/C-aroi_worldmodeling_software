"""Patcher (S12, R93-1 fix ii): l3_glacial_v1 -> v2.
 (1) FJORD-FAMILY TROUGH GEOMETRY as parameters (the fjord calibration is Stage E's): trunk cells of the fjord (8) and
     old-glaciated (17) families take --fjord-w0 / --fjord-wmax (km half-width), --fjord-g0 / --fjord-gmax (m of
     overdeepening) and --fjord-rcap (share of the local 10-km relief); every other glaciated trunk keeps v1's values.
     Defaults = v1's values, so a run without the flags is v1 (null path).
 (2) The trough-lake candidates report the CREATED depth ((fill - z) - (pre-pass fill - pre-pass z)), not the total fill
     depth (v1 overstated it beside deep pre-existing basins; the Ela Tarem list showed an 813 m 'candidate').
Illiriac relief (R93-4): the pass only lowers; U-troughs steepen the walls; nothing is smoothed."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_glacial_v1.py").read_text(encoding="utf-8")
p = p.replace('"""' + NL + 'l3_glacial_v1.py --',
              '"""' + NL + 'l3_glacial_v2.py -- v1 with the fjord-family trough geometry as parameters (--fjord-w0/-wmax/-g0/-gmax/-rcap; the' + NL
              + 'fjord calibration, R93-1) and the created (not total) depth on the trough-lake candidates.' + NL + NL
              + 'l3_glacial_v1.py --', 1)
R = [
    ('    ap.add_argument("--out", required=True)' + NL,
     '    ap.add_argument("--out", required=True)' + NL
     + '    ap.add_argument("--fjord-w0", type=float, default=W0)' + NL
     + '    ap.add_argument("--fjord-wmax", type=float, default=W_MAX)' + NL
     + '    ap.add_argument("--fjord-g0", type=float, default=G0)' + NL
     + '    ap.add_argument("--fjord-gmax", type=float, default=G_MAX)' + NL
     + '    ap.add_argument("--fjord-rcap", type=float, default=0.35)' + NL),
    ('    deep = np.where(trunk, np.minimum(np.minimum(G_MAX, G0 * ratio ** 0.3), 0.35 * relief10), 0.0)' + NL,
     '    fjf = np.isin(fam, (8, 17))                                    # v2: fjord / old-glaciated trunks take the fjord set' + NL
     + '    g0c = np.where(fjf, a.fjord_g0, G0); gmc = np.where(fjf, a.fjord_gmax, G_MAX); rcc = np.where(fjf, a.fjord_rcap, 0.35)' + NL
     + '    deep = np.where(trunk, np.minimum(np.minimum(gmc, g0c * ratio ** 0.3), rcc * relief10), 0.0)' + NL
     + '    del g0c, gmc, rcc' + NL),
    ('        wkm = np.minimum(W_MAX, W0 * ratio ** 0.3)' + NL,
     '        wkm = np.where(fjf, np.minimum(a.fjord_wmax, a.fjord_w0 * ratio ** 0.3), np.minimum(W_MAX, W0 * ratio ** 0.3))' + NL),
    ('    del zfill0' + NL, '    created = np.where(basin, (zfill - z) - (zfill0 - zD), 0.0)   # v2: the created depth' + NL + '    del zfill0' + NL),
    ('        dep = np.where(basin, zfill - z, 0.0)' + NL, '        dep = created' + NL),
    ('params=dict(SWE_G_mm=SWE_G, A_G0_km2=A_G0, G0_m=G0, G_MAX_m=G_MAX, W0_km=W0, W_MAX_km=W_MAX,',
     'params=dict(SWE_G_mm=SWE_G, A_G0_km2=A_G0, G0_m=G0, G_MAX_m=G_MAX, W0_km=W0, W_MAX_km=W_MAX, fjord_families=[8, 17], fjord_w0_km=a.fjord_w0, fjord_wmax_km=a.fjord_wmax, fjord_g0_m=a.fjord_g0, fjord_gmax_m=a.fjord_gmax, fjord_relief_cap=a.fjord_rcap,'),
]
for a_, b_ in R:
    assert p.count(a_) == 1, a_[:70]
    p = p.replace(a_, b_, 1)
(S / "l3_glacial_v2.py").write_text(p, encoding="utf-8"); print("glacial v2 written")
