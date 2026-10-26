"""Reserve local lone height headroom for the existing family roughness.

REUSE CHECK: v59 owns the local cone, family roughness, source guards, tile
signatures and reports. This parent-pinned extension adds one opt-in height
budget to those same operations. It does not replace the erosion engine.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v59.py"
TARGET = HERE / "l3_mountain_lem_v60.py"
EXPECTED = "d588abecf42802d3202596d383f0983fb1f06e62221fff930c8604c15eb56a64"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: v59 roughness-budget anchor changed: " + old[:90])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: v59 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, "#!/usr/bin/env python3\n",
                "#!/usr/bin/env python3\n"
                "# REUSE CHECK: v59 owns the lone cone, family roughness and local\n"
                "# ceiling guard; v60 budgets their combined start height.\n")
    body = once(body,
                '    ap.add_argument("--lone-ceiling-review-exception", metavar="COUNT:MAX_M", help="v59: opt-in exact-count/bounded-height review exception; never terrain acceptance")',
                '    ap.add_argument("--lone-ceiling-review-exception", metavar="COUNT:MAX_M", help="v59: opt-in exact-count/bounded-height review exception; never terrain acceptance")\n'
                '    ap.add_argument("--lone-roughness-budget", action="store_true", help="v60: reserve local ceiling headroom for family roughness on lone cells")')
    body = once(body,
                '    if a.lone_ceiling_review_exception and not a.lone_cone_local_ceiling:\n'
                '        ap.error("--lone-ceiling-review-exception requires --lone-cone-local-ceiling")',
                '    if a.lone_ceiling_review_exception and not a.lone_cone_local_ceiling:\n'
                '        ap.error("--lone-ceiling-review-exception requires --lone-cone-local-ceiling")\n'
                '    if a.lone_roughness_budget and not (a.lone_cone_local_ceiling and a.family_rough):\n'
                '        ap.error("--lone-roughness-budget requires local cone ceiling and family roughness")')
    body = once(body,
                '    lcc_aff55 = None  # v55: only actual prepared-start changes affect tile signatures',
                '    lcc_aff55 = None  # v55: only actual prepared-start changes affect tile signatures\n'
                '    rough_budget60 = None  # v60: opt-in reservation for lone roughness')
    body = once(body,
                '            if n_l0:\n'
                '                touch = np.zeros(n_l0 + 1, bool)',
                '            if n_l0 and a.lone_roughness_budget:\n'
                '                rough_budget60 = np.zeros((H, W), np.float32)\n'
                '                eligible60 = dom & (cls == 5) & ~prot & ~((upl > 0) if upl is not None else False)\n'
                '                if ps_rel is not None:\n'
                '                    eligible60 &= ~ps_rel\n'
                '                for code60, spec60 in (FAM_ROUGH if a.family_rough_v == 1 else FAM_ROUGH2).items():\n'
                '                    rough_budget60[eligible60 & (fam == code60)] = np.float32(2.5 * spec60[0])\n'
                '            if n_l0:\n'
                '                touch = np.zeros(n_l0 + 1, bool)')
    body = once(body,
                '                    zs = np.where(lm, np.maximum(zs, np.minimum(bgp_l, np.where(np.isfinite(ceil), ceil, np.inf) - 1.0)), zs).astype(np.float32)   # v26: bgp_l',
                '                    local_limit60 = (np.where(np.isfinite(ceil), ceil, np.inf) - 1.0\n'
                '                                     - (rough_budget60 if rough_budget60 is not None else 0.0))\n'
                '                    zs = np.where(lm, np.maximum(zs, np.minimum(bgp_l, local_limit60)), zs).astype(np.float32)   # v26: bgp_l')
    body = once(body,
                '                            bounded55_ = np.minimum(cone_, np.where(np.isfinite(c55_), c55_ - 1.0, np.inf))',
                '                            reserve60_ = rough_budget60[sll_] if rough_budget60 is not None else 0.0\n'
                '                            bounded55_ = np.minimum(cone_, np.where(np.isfinite(c55_), c55_ - 1.0 - reserve60_, np.inf))')
    body = once(body,
                '    fam_rough_rep = {}\n'
                '    if a.family_rough:',
                '    fam_rough_rep = {}\n'
                '    budget_limited60 = 0\n'
                '    if a.family_rough:')
    body = once(body,
                '            zs[mf] = zs[mf] + amp_m * rel_[mf]',
                '            if a.lone_roughness_budget:\n'
                '                delta60 = amp_m * rel_[mf]\n'
                '                c60 = (cls[mf] == 5) & ~prot[mf] & np.isfinite(ceil[mf])\n'
                '                if c60.any():\n'
                '                    cap60 = np.maximum(ceil[mf][c60] - 1.0 - zs[mf][c60], 0.0)\n'
                '                    before60 = delta60[c60].copy()\n'
                '                    delta60[c60] = np.minimum(delta60[c60], cap60)\n'
                '                    budget_limited60 += int((before60 > delta60[c60] + 1e-3).sum())\n'
                '                zs[mf] = zs[mf] + delta60\n'
                '            else:\n'
                '                zs[mf] = zs[mf] + amp_m * rel_[mf]')
    body = once(body,
                '        print(\'v12 family roughness:\', fam_rough_rep, flush=True)',
                '        print(\'v12 family roughness:\', fam_rough_rep, flush=True)\n'
                '        if a.lone_roughness_budget:\n'
                '            print("v60 lone roughness height budget: " + json.dumps(dict(\n'
                '                reserved_cells=int((rough_budget60 > 0).sum()) if rough_budget60 is not None else 0,\n'
                '                positive_relief_limited_cells=budget_limited60), sort_keys=True), flush=True)')
    body = once(body,
                'gates=g, all_green=all(g.values()) and a.prefix_steps is None and not (lcc_rep55 and lcc_rep55["review_exception"]), tile_ledger=ledger)',
                'gates=g, all_green=all(g.values()) and a.prefix_steps is None and not (lcc_rep55 and lcc_rep55["review_exception"]),\n'
                '                  **({"lone_roughness_budget_v60": dict(enabled=True, reserved_cells=int((rough_budget60 > 0).sum()) if rough_budget60 is not None else 0, positive_relief_limited_cells=budget_limited60)} if a.lone_roughness_budget else {}), tile_ledger=ledger)')
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: v60 exists with different content")
    if not TARGET.exists():
        with TARGET.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
