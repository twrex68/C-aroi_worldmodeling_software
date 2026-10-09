#!/usr/bin/env python3
"""
make_mountain_lem_v24.py -- driver v24 = v23 + --pass-ramp: THE GRADED APPROACH of a shaped pass whose route proof fails
(flag OFF by default; off = v23 bit-for-bit; post-model, so the tile signature is v23's and tiles resume).

Why (agent_D, 2026-09-27, LP complex 14 of mountain_lem_20260926_v7_lp, the one red gate pass_route_proof): the
sub-graph of cells <= control + tol is connected (657 of 666 region cells, one component), but the minimal max-step that
joins the two sides' low ground inside it is 0.418 (> the frozen 0.25). The complex is 4-9 native rows (9-20 km) thick
N-S; the crest band (thickened toward side 1) fills its south half, so the crest (2,070-2,105 m) touches the side-1
approach zone directly on most columns, and that zone (R91 margin, class 11, its uplift faded to ~0 at the contact) was
cut by the landscape model ~490 m below its start (1,301 -> 815 m): a 1,100-1,300 m drop over one 2.25-2.65 km step.
Every frontier edge of the set side 1 reaches at <= 0.25 ends on a crest cell (grade 0.42-0.54). Lowering cannot help
(the crest is the authored col); the approach must be RAISED to a grade, and the grade must reach into the zone beyond
the polygon.

The fix: pass_ramp_floor = max over the crest cells c of (Hc(c) - PASS_RAMP_G x geodesic distance), PASS_RAMP_G =
0.9 x the proof's 0.25, inside the proof's region (the complex + its two approach zones); for each shaped two-sided
complex whose proof fails on route or usable share, the domain cells of that region under the floor are raised to it
(released cells kept PASS_GRADE_MIN below their crest; every cell at or under the proof's limit; the crest and held cells
untouched; a zone ceiling lower than the floor is lifted and reported). Complexes the proof already passes are left
bit-exact. The proof itself is untouched (ADQ-119).

    python make_mountain_lem_v24.py [--src scripts/l3_mountain_lem_v23.py] [--out scripts/l3_mountain_lem_v24.py]
"""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v24 (2026-09-27, agent_D; LP pass complex 14): --pass-ramp -- a shaped two-sided pass whose route proof fails (no\n"
            "route under the control + tol with steps <= the grade limit, or the usable crest share short) takes the GRADED\n"
            "APPROACH FLOOR: the domain cells of its complex and approach zones under max_c(Hc(c) - PASS_RAMP_G x distance)\n"
            "(PASS_RAMP_G = 0.9 x the proof's grade limit) are raised to it; the proof is untouched (ADQ-119); passes the proof\n"
            "already proves are left bit-exact. Post-model (the tile signature is v23's). Flag off == v23 bit-exact.\n")

REPL = [
    # 1. the constant
    ("PASS_FOOT30_KM = 30.0                      # information only (not gated): the lowest crossing within 30 km of the crest\n",
     "PASS_FOOT30_KM = 30.0                      # information only (not gated): the lowest crossing within 30 km of the crest\n"
     "PASS_RAMP_G = 0.9 * PASS_ROUTE_GRADE_MAX   # v24 (--pass-ramp): the graded approach floor falls from the crest at 0.9 x the proof's limit\n"),
    # 2. the floor
    ("\n\ndef lone_ring(lab_l, i, sll, cls, rpx):\n",
     "\n\ndef pass_ramp_floor(r):\n"
     "    \"\"\"v24 (--pass-ramp): the GRADED APPROACH FLOOR of a shaped two-sided complex. F(x) = max over the crest cells c of\n"
     "    (Hc(c) - PASS_RAMP_G x the geodesic distance from c to x, km), inside the proof's region (the complex and its two\n"
     "    approach zones): every crest cell then descends to any neighbour at <= PASS_RAMP_G, and F falls at <= PASS_RAMP_G\n"
     "    along every edge (one Dijkstra from a virtual top joined to each crest cell by (max Hc - Hc(c)) / PASS_RAMP_G).\n"
     "    Returns (F, region); F = -inf outside the region or where the crest cannot be reached.\"\"\"\n"
     "    from scipy.sparse import csr_matrix, hstack, vstack\n"
     "    from scipy.sparse.csgraph import dijkstra\n"
     "    cx = r[\"cx\"]; dyk, dxk = r[\"dyk\"], r[\"dxk\"]\n"
     "    reg = cx.copy()\n"
     "    for z_ in r[\"zones\"]:\n"
     "        reg |= z_\n"
     "    Fl = np.full(cx.shape, -np.inf)\n"
     "    cr = r[\"crest\"] & reg\n"
     "    if not cr.any():\n"
     "        return Fl, reg\n"
     "    G_, idx, ys, xs = _grid_graph(reg, dyk, dxk)\n"
     "    n = ys.size\n"
     "    ci = idx[cr]\n"
     "    hc = np.asarray(r[\"Hc\"], np.float64)[cr]\n"
     "    off = (hc.max() - hc) / (PASS_RAMP_G * 1000.0) + 1e-9          # km (> 0: a sparse zero is no edge)\n"
     "    top = csr_matrix((off, (np.zeros(ci.size, np.int64), ci)), shape=(1, n))\n"
     "    Gv = vstack([hstack([G_, csr_matrix((n, 1))]), hstack([top, csr_matrix((1, 1))])]).tocsr()\n"
     "    dd = dijkstra(Gv, directed=True, indices=n)[:n]\n"
     "    Fl[ys, xs] = np.where(np.isfinite(dd), hc.max() - PASS_RAMP_G * 1000.0 * dd, -np.inf)\n"
     "    return Fl, reg\n"
     "\n\ndef lone_ring(lab_l, i, sll, cls, rpx):\n"),
    # 3. the flag
    ("    a = ap.parse_args()\n",
     "    ap.add_argument(\"--pass-ramp\", action=\"store_true\", help=\"v24: a shaped pass whose route proof fails (no route, or the usable crest share short) takes the graded approach floor max_c(Hc(c) - PASS_RAMP_G x distance) over its complex and approach zones (raise only; off = v23)\")\n"
     "    a = ap.parse_args()\n"),
    # 4. the graded approach, after the final clamp and floor, before the gates
    ("    # ---- gates and metrics\n    g = {}\n",
     "    # v24 (--pass-ramp; LP complex 14 of mountain_lem_20260926_v7_lp): THE GRADED APPROACH. A shaped two-sided complex whose\n"
     "    # route proof fails on this surface (no route under the control + tol with steps <= the grade limit, or the usable\n"
     "    # crest share short) takes the graded approach floor (pass_ramp_floor): the domain cells of its complex and approach\n"
     "    # zones under max_c(Hc(c) - PASS_RAMP_G x distance) are RAISED to it (released cells kept PASS_GRADE_MIN below their\n"
     "    # crest, every cell at or under the proof's limit); the crest, the held cells and every cell above the floor are\n"
     "    # untouched; a zone cell's ceiling lower than the floor is lifted to it (reported). The proof is not touched (ADQ-119);\n"
     "    # a complex the proof already passes is left bit-exact. Post-model: the tile signature is v23's.\n"
     "    pr_rep = None; ps_ramp = None\n"
     "    if a.pass_ramp and ps_rows:\n"
     "        pr_rep = dict(constants=dict(ramp_g=PASS_RAMP_G, route_grade_max=PASS_ROUTE_GRADE_MAX), complexes=[])\n"
     "        ps_ramp = np.zeros((H, W), np.float32)\n"
     "        for r_ in ps_rows:\n"
     "            if r_[\"s2\"] is None:\n"
     "                continue\n"
     "            p0_, _ = pass_route_proof(z, r_)\n"
     "            if p0_.get(\"route\") is not None and p0_.get(\"ok_usable\"):\n"
     "                continue\n"
     "            Fl_, reg_ = pass_ramp_floor(r_)\n"
     "            bs_ = r_[\"bs\"]; zb_ = z[bs_]; cb_ = ceil[bs_]\n"
     "            lim_ = np.where(r_[\"cx\"], r_[\"Hc\"] + r_[\"tol\"], r_[\"ctrl_med\"] + r_[\"tol\"])\n"
     "            nv_ = np.minimum(np.minimum(Fl_, np.where(r_[\"cx\"], r_[\"Hc\"] - PASS_GRADE_MIN * r_[\"gc\"] * 1000.0, np.inf)), lim_)\n"
     "            md_ = reg_ & dom[bs_] & ~prot[bs_] & ~r_[\"crest\"] & np.isfinite(nv_) & (zb_.astype(np.float64) < nv_)\n"
     "            fill_ = (nv_ - zb_.astype(np.float64))[md_]\n"
     "            lift_ = md_ & np.isfinite(cb_) & (cb_ < nv_)\n"
     "            cb_[lift_] = nv_[lift_]\n"
     "            zb_[md_] = nv_[md_].astype(np.float32)\n"
     "            rb_ = ps_ramp[bs_]; rb_[md_] = fill_.astype(np.float32)\n"
     "            p1_, _ = pass_route_proof(z, r_)\n"
     "            pr_rep[\"complexes\"].append(dict(\n"
     "                id=r_[\"id\"], bbox=r_[\"bbox\"],\n"
     "                before=dict(route=p0_.get(\"route\") is not None, ok=p0_.get(\"ok\"), usable_crest_share=p0_.get(\"usable_crest_share\"), note=p0_.get(\"note\")),\n"
     "                raised_px=int(md_.sum()), raised_complex_px=int((md_ & r_[\"cx\"]).sum()), raised_zone_px=int((md_ & ~r_[\"cx\"]).sum()),\n"
     "                fill_m_p50_p90_max=[round(float(np.percentile(fill_, 50)), 1), round(float(np.percentile(fill_, 90)), 1), round(float(fill_.max()), 1)] if fill_.size else None,\n"
     "                ceiling_lifted_px=int(lift_.sum()),\n"
     "                after=dict(ok=p1_.get(\"ok\"), ok_route=p1_.get(\"ok_route\"), ok_usable=p1_.get(\"ok_usable\"), ok_shape=p1_.get(\"ok_shape\"),\n"
     "                           usable_crest_share=p1_.get(\"usable_crest_share\"), max_grade=(p1_.get(\"route\") or {}).get(\"max_grade\"))))\n"
     "        print(\"v24 pass ramp:\", pr_rep[\"complexes\"], flush=True)\n"
     "    # ---- gates and metrics\n    g = {}\n"),
    # 5. the report (only with the flag: off, the report keys are v23's)
    ("pass_saddles_v19=ps_rep,",
     "pass_saddles_v19=ps_rep, **({'pass_ramp_v24': pr_rep} if a.pass_ramp else {}),"),
    # 6. the raised cells saved beside the pass frame
    ("            np.savez_compressed(out / 'pass_frame_v19.npz', released=ps_rel, crest=ps_crest)\n"
     "    (out / \"report.json\").write_text(json.dumps(report, indent=1), encoding=\"utf-8\")\n",
     "            np.savez_compressed(out / 'pass_frame_v19.npz', released=ps_rel, crest=ps_crest)\n"
     "    if ps_ramp is not None:                            # v24: the graded approach's fill (m; 0 where nothing was raised)\n"
     "        np.savez_compressed(out / 'pass_ramp_v24.npz', fill=ps_ramp)\n"
     "    (out / \"report.json\").write_text(json.dumps(report, indent=1), encoding=\"utf-8\")\n"),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:70]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)                       # the head docstring: its opening quotes must be at the head
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    return text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v23.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v24.py"))
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    out.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"wrote {out} from {src}")


if __name__ == "__main__":
    main()
