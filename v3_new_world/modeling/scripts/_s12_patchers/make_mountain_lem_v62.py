"""R151: opt-in local core targets and graded counter-climb repair.

REUSE CHECK: the v61 lone fit already preserves the model's relief; its component
maximum target can instead belong to a low-source shoulder. The v24 ramp helper
already builds the geodesic grade envelope, but crest seeds alone cannot remove
route counter-climb. Extend those two sites, preserving all growth and gates.
Derivation and bounded evidence: LP_POST_REVIEW_REPAIR_SCOPE_2026-10-28.md.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
PARENT = HERE / 'l3_mountain_lem_v61.py'
TARGET = HERE / 'l3_mountain_lem_v62.py'
EXPECTED = 'a87fe92a64aed3252aa8fa616d25a65a7d9b4755816f25de5af539c9f1c9fa13'


def main():
    raw = PARENT.read_bytes()
    assert sha256(raw).hexdigest() == EXPECTED, 'Parent identity changed'
    body = raw.decode('utf-8').replace('\r\n', '\n')
    parent = body
    edits = []

    def once(old, new):
        nonlocal body
        assert body.count(old) == 1, f'Anchor count changed: {old[:70]}'
        body = body.replace(old, new, 1)
        edits.append((old, new))

    once('#!/usr/bin/env python3\n', '#!/usr/bin/env python3\n'
         '# REUSE CHECK: v62 extends the existing post-model lone target and pass ramp.\n'
         '# Both options are off by default; raw growth and checkpoint identities are unchanged.\n')
    once('    a = ap.parse_args()\n',
         '    ap.add_argument("--lone-core-target", action="store_true", help="v62: fit each lone to the local target at its pre-fit model summit, retaining the existing prominence and shape rules")\n'
         '    ap.add_argument("--pass-counter-ramp", action="store_true", help="v62: seed the existing grade envelope with the least raise-only monotone profile of a counter-climbing route")\n'
         '    a = ap.parse_args()\n'
         '    if a.lone_core_target and not a.lone_prominence:\n'
         '        ap.error("--lone-core-target requires --lone-prominence")\n'
         '    if a.pass_counter_ramp and not a.pass_ramp:\n'
         '        ap.error("--pass-counter-ramp requires --pass-ramp")\n')
    once('    lp_deferred = []\n', '    lp_deferred = []\n    core_targets62 = []\n')
    once('            new_ = lp_rebase(i_, sll_, top_)\n',
         '            if a.lone_core_target:\n'
         '                if ltgt is None:\n'
         '                    raise SystemExit("REFUSED v62: local lone target field missing")\n'
         '                cy62, cx62 = np.unravel_index(np.argmax(np.where(m_, zz[sll_], -np.inf)), m_.shape)\n'
         '                local62 = float(ltgt[sll_][cy62, cx62])\n'
         '                if not np.isfinite(local62):\n'
         '                    raise SystemExit("REFUSED v62: nonfinite core target")\n'
         '                core_targets62.append(dict(lone=int(i_), y=int(sll_[0].start + cy62 + y0w), x=int(sll_[1].start + cx62 + x0w),\n'
         '                    component_target_m=float(top_), core_target_m=local62, model_height_m=float(zz[sll_][cy62, cx62]),\n'
         '                    source_height_m=float(z_rec[sll_][cy62, cx62]), source_peak_m=float(z_rec[sll_][m_].max())))\n'
         '                top_ = local62\n'
         '            new_ = lp_rebase(i_, sll_, top_)\n')
    once('def pass_ramp_floor(r):\n', 'def pass_ramp_floor(r, route_seeds=None):\n')
    once('    hc = np.asarray(r["Hc"], np.float64)[cr]\n',
         '    heights62 = np.asarray(r["Hc"], np.float64)\n'
         '    if route_seeds is not None:\n'
         '        # Same geodesic envelope, with monotone route points as additional seeds.\n'
         '        cr = cr | route_seeds[0]\n'
         '        ci = idx[cr]\n'
         '        heights62 = np.where(route_seeds[0], route_seeds[1], heights62)\n'
         '    hc = heights62[cr]\n')
    once('            p0_, _ = pass_route_proof(z, r_)\n'
         '            if p0_.get("route") is not None and p0_.get("ok_usable"):\n'
         '                continue\n'
         '            Fl_, reg_ = pass_ramp_floor(r_)\n',
         '            p0_, path62 = pass_route_proof(z, r_)\n'
         '            rt62 = p0_.get("route")\n'
         '            counter62 = bool(a.pass_counter_ramp and rt62 and\n'
         '                rt62["counter_climb_m"] > max(PASS_COUNTER_M, PASS_COUNTER_FRAC * rt62["relief_m"]))\n'
         '            if p0_.get("route") is not None and p0_.get("ok_usable") and not counter62:\n'
         '                continue\n'
         '            seeds62 = None\n'
         '            if counter62:\n'
         '                bs62 = r_["bs"]\n'
         '                py62 = np.asarray(path62["y"]) - bs62[0].start; px62 = np.asarray(path62["x"]) - bs62[1].start\n'
         '                pz62 = z[bs62][py62, px62].astype(np.float64); k62 = int(np.argmax(pz62))\n'
         '                mono62 = np.r_[np.maximum.accumulate(pz62[:k62+1]), np.maximum.accumulate(pz62[k62:][::-1])[::-1][1:]]\n'
         '                sm62 = np.zeros(r_["cx"].shape, bool); sh62 = r_["Hc"].copy()\n'
         '                sm62[py62, px62] = True; sh62[py62, px62] = mono62\n'
         '                seeds62 = (sm62, sh62)\n'
         '            Fl_, reg_ = pass_ramp_floor(r_, route_seeds=seeds62)\n')
    once('    if pit_points52 is not None:\n        report[\'pit_trace_v52\']',
         '    if a.lone_core_target:\n'
         '        report["lone_core_target_v62"] = dict(enabled=True, rows=core_targets62)\n'
         '    if a.pass_counter_ramp:\n'
         '        report["pass_counter_ramp_v62"] = dict(enabled=True, proof_changed=False, grade=PASS_RAMP_G)\n'
         '    if pit_points52 is not None:\n        report[\'pit_trace_v52\']')
    ast.parse(body, filename=str(TARGET))
    reverse = body
    for old, new in reversed(edits):
        assert reverse.count(new) == 1
        reverse = reverse.replace(new, old, 1)
    assert reverse == parent, 'Unaccounted parent change'
    if TARGET.exists():
        assert TARGET.read_text(encoding='utf-8') == body, 'Existing v62 differs'
    else:
        with TARGET.open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(body)
    print(TARGET.name, sha256(TARGET.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
