import shutil
from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
src, dst = D / "c1_l4_ocean_repointed_v6.py", D / "c1_l4_ocean_repointed_v7.py"
s = src.read_text(encoding="utf-8")


def R(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (s.count(a), a[:70])
    s = s.replace(a, b)


R('"""L4 ocean — the v20 solver RE-POINTED at the new map, v6 (hold RELEASED R62).\n',
  '''"""L4 ocean — the v20 solver RE-POINTED at the new map, v7 (= v6 + F05 f/H, R66-6).

=== v7 (R66-6, D08): F05 -- depth-aware f/H steering, and experiment freezes ===
v7 = v6 + four things, with v6's behaviour reproduced EXACTLY in --topo flat
(regression-tested against l4_ocean_20260922_v6_base):

1. --freeze / --purpose: every input through the loader from a named freeze;
   purpose 'experiment' admits the D08 ridge bed from an _exp_ freeze only.
2. --topo fh: the homogeneous barotropic vorticity equation WITH topography,
   derived by curling the depth-integrated momentum equation divided by H:
       J(psi, f/H) + div( (r/H) grad psi ) = curl( tau / (rho H) )
   multiplied through by the local H so that for uniform H it reduces
   term-by-term to v6's  beta psi_x + r lap psi = curl(tau)/rho :
       H J(psi, q) + r lap psi = curl(tau)/rho - (grad H x tau)_z/(rho H)
   with q = f/H_e. The friction term keeps v6's non-conservative form r lap psi
   (the grad(r/H).grad(psi) term is omitted, as in v6): ONE LEVER, the J term. The island rule is the circulation integral of the same
   momentum/H, so its drag and wind terms are both divided by the local H.
3. H_e, the depth the flow FEELS: min(H, H_c), smoothed 100 km over ocean
   (normalized convolution, so coasts do not see land as a cliff).
   WHY A CAP EXISTS AT ALL: a homogeneous model OVER-STEERS. Stratification
   shields the wind-driven upper ocean from most bottom relief (baroclinic
   compensation / JEBAR; Holland 1967), which is why flat-bottom Sverdrup gyres
   match observation better than homogeneous topographic ones. H_c is not
   knowable from this model; it is BRACKETED (full depth vs capped), never tuned.
4. HYBRID differencing of the J term: centred where the cell Peclet number
   |a| d / (2 H r_e) <= 1, upwind where it exceeds 1. Topographic beta over a
   slope is 10-100x planetary beta, and a centred first-order term then rings;
   upwinding keeps the sign structure of an M-matrix. For flat bottom P ~ 0.2,
   so it is centred -- which is why a uniform-depth fh run must reproduce flat.
''')
R('def main(run, rb_scale=1.0, tag="base"):\n    GEN = GEN_ROOT / f"l4_ocean_20260922_v6_{tag}"',
  'FREEZE_PATH, PURPOSE = None, "solve"\n\n\n'
  'def main(run, rb_scale=1.0, tag="base", freeze=None, purpose="solve", topo="flat",\n'
  '         hc=None, uniform_test=False):\n'
  '    global FREEZE_PATH, PURPOSE\n'
  '    FREEZE_PATH, PURPOSE = (Path(freeze) if freeze else None), purpose\n'
  '    GEN = GEN_ROOT / f"l4_ocean_20260922_v7_{tag}"')
for nm in ('"bed"', '"physics_mask"', '"winds"'):
    R(f'CL.load({nm}, purpose="solve",', f'CL.load({nm}, purpose=PURPOSE, freeze_path=FREEZE_PATH,')
R('CL.load("passage_contracts", purpose="solve")',
  'CL.load("passage_contracts", purpose=PURPOSE, freeze_path=FREEZE_PATH)')
R('"input_graph": CL.provenance(),', '"input_graph": CL.provenance(FREEZE_PATH),')
body = s.split("def main")[1].split('if __name__')[0]
assert 'purpose="solve",' not in body.replace('purpose="solve", topo', ''), "unconverted load"

R('''    r_field = R_B_eff / H_m + R_EDDY + R_CHAN * w_fd[:, None]
''', '''    r_field = R_B_eff / H_m + R_EDDY + R_CHAN * w_fd[:, None]

    # ---- v7: the f/H operator ingredients (F05) ---------------------------
    TOPO = topo
    n_upw = 0
    if TOPO == "fh":
        f_cor = 2 * OMEGA * np.sin(phi)
        He = np.minimum(H_m, hc) if hc else H_m.copy()
        m_oc = ocean.astype(float)
        sig_y = 100.0e3 / dy
        num = np.empty_like(He)
        den = np.empty_like(He)
        for i in range(MR):
            sx = min(100.0e3 / max(R_M * DLAM * max(abs(cosp[i]), COS_SAFE), 1.0), MC / 4)
            num[i] = ndimage.gaussian_filter1d(He[i] * m_oc[i], sx, mode="wrap")
            den[i] = ndimage.gaussian_filter1d(m_oc[i], sx, mode="wrap")
        num = ndimage.gaussian_filter1d(num, sig_y, axis=0, mode="nearest")
        den = ndimage.gaussian_filter1d(den, sig_y, axis=0, mode="nearest")
        He = np.where(den > 1e-6, num / np.maximum(den, 1e-12), float(He.max()))
        He = np.clip(He, H_MIN, H_MAX)
        if uniform_test:
            He = np.full_like(H_m, 4000.0)
        q = f_cor[:, None] / He
        qy = np.zeros_like(q)
        qy[1:-1] = (q[:-2] - q[2:]) / (2 * dy)          # north positive
        qy[0], qy[-1] = qy[1], qy[-2]
        dxr = (R_M * DLAM * np.maximum(np.abs(cosp), COS_SAFE))[:, None]
        qx = (np.roll(q, -1, 1) - np.roll(q, 1, 1)) / (2 * dxr)
        Hx = (np.roll(He, -1, 1) - np.roll(He, 1, 1)) / (2 * dxr)
        Hy = np.zeros_like(He)
        Hy[1:-1] = (He[:-2] - He[2:]) / (2 * dy)
        a_x = He * qy                   # multiplies psi_x  (uniform H: = beta)
        a_y = -He * qx                  # multiplies psi_y
        c_fr = r_field / He             # friction coefficient inside div()
        topo_rhs = -(Hx * tauy - Hy * taux) / (RHO_W * He)
        ratio = np.abs(a_x) / np.maximum(beta[:, None], 1e-30)
        print(f"  F05 f/H: H_c = {hc if hc else 'full depth'}"
              f"{' [UNIFORM 4000 m TEST]' if uniform_test else ''}; |a_x|/beta over "
              f"ocean p50 {np.median(ratio[usable]):.2f}, p90 "
              f"{np.percentile(ratio[usable], 90):.1f}, p99 {np.percentile(ratio[usable], 99):.1f}")
''')
R('''            k = idx[i, j]
            r_ij = r_field[i, j]
            diag = 0.0
''', '''            k = idx[i, j]
            r_ij = r_field[i, j]
            diag = 0.0
            if TOPO == "fh":
                H0 = He[i, j]
                for (ii, jj, d) in ((i, (j - 1) % MC, dx), (i, (j + 1) % MC, dx),
                                    (i - 1, j, dy), (i + 1, j, dy)):
                    if ii < 0 or ii >= MR:
                        continue
                    wet = usable[ii, jj]
                    # ONE LEVER: friction is v6's form exactly (r_ij on every
                    # face; H0 * r_ij/H0 = r_ij). The conservative face-averaged
                    # div((r/H) grad psi) is a SEPARATE change -- it adds the
                    # grad(r/H).grad(psi) term v6 omits and, at shelves where r
                    # jumps ~40x, it moved the ACC 177 -> 54 Sv in the uniform
                    # test. Declared omission, same as v6.
                    coef = H0 * c_fr[i, j] / d ** 2
                    diag -= coef
                    if wet:
                        add(k, idx[ii, jj], coef)
                    elif lab[ii, jj] in isl_index:
                        add(k, n_oc + isl_index[lab[ii, jj]], coef)
                # J term, hybrid centred/upwind: a_x psi_x + a_y psi_y
                for (aa, d, fwd, bwd) in ((a_x[i, j], dx, (i, (j + 1) % MC), (i, (j - 1) % MC)),
                                          (a_y[i, j], dy, (i - 1, j), (i + 1, j))):
                    if aa == 0.0:
                        continue
                    pe = abs(aa) * d / (2 * H0 * c_fr[i, j])
                    if pe <= 1.0:
                        terms = ((fwd, aa / (2 * d)), (bwd, -aa / (2 * d)))
                    else:
                        n_upw += 1
                        terms = (((fwd, aa / d), ((i, j), -aa / d)) if aa > 0
                                 else ((bwd, -aa / d), ((i, j), aa / d)))
                    for ((ii, jj), cc) in terms:
                        if ii < 0 or ii >= MR:
                            continue
                        if (ii, jj) == (i, j):
                            diag += cc
                        elif usable[ii, jj]:
                            add(k, idx[ii, jj], cc)
                        elif lab[ii, jj] in isl_index:
                            add(k, n_oc + isl_index[lab[ii, jj]], cc)
                add(k, k, diag)
                rhs[k] = curl[i, j] / RHO_W + topo_rhs[i, j]
                continue
''')
R('''                c = r_field[i, j] * dl / dn          # WET-side coefficient
''', '''                c = r_field[i, j] * dl / dn          # WET-side coefficient
                if TOPO == "fh":
                    c /= He[i, j]                    # v7: circulation of momentum/H
''')
R('''                wind += -(taux[i, j] * di + tauy[i, j] * dj) * dl / RHO_W
''', '''                wind += (-(taux[i, j] * di + tauy[i, j] * dj) * dl / RHO_W
                         / (He[i, j] if TOPO == "fh" else 1.0))
''')
R('''    print(f"assembled in {time.time()-t0:.0f}s; solving ...", flush=True)''',
  '''    if TOPO == "fh":
        print(f"  F05 hybrid differencing: {n_upw:,} upwinded J terms "
              f"({100 * n_upw / max(2 * n_oc, 1):.1f}% of 2 x {n_oc:,})")
    print(f"assembled in {time.time()-t0:.0f}s; solving ...", flush=True)''')
R('''    out = {"producer": "c1_l4_ocean_repointed_v6.py", "date": str(date.today()),
           "variant": tag, "rb_scale": rb_scale,''', '''    out = {"producer": "c1_l4_ocean_repointed_v7.py", "date": str(date.today()),
           "variant": tag, "rb_scale": rb_scale,
           "v7": {"topo": TOPO, "H_c_m": hc, "uniform_test": uniform_test,
                  "freeze": str(FREEZE_PATH) if FREEZE_PATH else "default (loader FREEZE)",
                  "purpose": PURPOSE, "upwinded_J_terms": n_upw},''')
R('''"units": "SI", "producer_version": 6},''', '''"units": "SI", "producer_version": 7},''')
R('''    ap.add_argument("--tag", default="base")
    a = ap.parse_args()
    main(a.run, a.rb_scale, a.tag)''', '''    ap.add_argument("--tag", default="base")
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--topo", default="flat", choices=["flat", "fh"])
    ap.add_argument("--hc", type=float, default=None,
                    help="f/H compensation depth cap, m (None = full depth)")
    ap.add_argument("--uniform-test", action="store_true",
                    help="fh operator with uniform 4000 m depth: must reproduce flat")
    a = ap.parse_args()
    main(a.run, a.rb_scale, a.tag, a.freeze, a.purpose, a.topo, a.hc, a.uniform_test)''')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name)
