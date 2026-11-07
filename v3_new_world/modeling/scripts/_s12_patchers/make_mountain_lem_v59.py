"""Keep the Stage D v58 terrain path and add a bounded review exception.

REUSE CHECK: searched v58's local-ceiling refusal, v57/v58 trace, and the
existing Stage D report. The author retained the measured roughness behavior;
this same-line version changes only whether that exact anomaly stops a review
candidate. It never changes the terrain equations or default guard.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v58.py"
TARGET = HERE / "l3_mountain_lem_v59.py"
EXPECTED = "31fc2cc4abe1aee61c4681cb50fd17f4fb835390e0f26a159fcfd08d511546db"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: Stage D v58 review anchor changed: " + old[:90])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage D v58 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, '#!/usr/bin/env python3\n',
                '#!/usr/bin/env python3\n'
                '# REUSE CHECK: v58 owns exact Stage D preparation and trace;\n'
                '# v59 only permits one measured author-directed review exception.\n')
    body = once(body,
                '    ap.add_argument("--lone-stage-trace", action="store_true", help="v58: report preparation stages at the existing ceiling refusal")',
                '    ap.add_argument("--lone-stage-trace", action="store_true", help="v58: report preparation stages at the existing ceiling refusal")\n'
                '    ap.add_argument("--lone-ceiling-review-exception", metavar="COUNT:MAX_M", help="v59: opt-in exact-count/bounded-height review exception; never terrain acceptance")')
    body = once(body,
                '    a = ap.parse_args()\n',
                '    a = ap.parse_args()\n'
                '    if a.lone_ceiling_review_exception and not a.lone_cone_local_ceiling:\n'
                '        ap.error("--lone-ceiling-review-exception requires --lone-cone-local-ceiling")\n')
    body = once(body,
                '        if n55_bad:\n'
                '            if a.lone_ceiling_trace:',
                '        review59 = None\n'
                '        if a.lone_ceiling_review_exception is not None:\n'
                '            parts59 = a.lone_ceiling_review_exception.split(":")\n'
                '            if len(parts59) != 2:\n'
                '                raise SystemExit("REFUSED v59: review exception needs COUNT:MAX_M")\n'
                '            try:\n'
                '                review59 = (int(parts59[0]), float(parts59[1]))\n'
                '            except ValueError:\n'
                '                raise SystemExit("REFUSED v59: review exception numbers invalid")\n'
                '            if review59[0] <= 0 or not np.isfinite(review59[1]) or review59[1] <= 0:\n'
                '                raise SystemExit("REFUSED v59: review exception bounds invalid")\n'
                '        if n55_bad:\n'
                '            if a.lone_ceiling_trace:')
    body = once(body,
                '            raise SystemExit(f"REFUSED v55: {n55_bad} lone prepared-start cells exceed local ceiling")\n'
                '        lcc_rep55 = dict(enabled=True, inspected_cells=int(c55_mask.sum()),\n'
                '                         changed_start_cells=int(lcc_aff55.sum()) if lcc_aff55 is not None else 0,\n'
                '                         ceiling_excess_cells=0, tolerance_m=0.001)',
                '            observed_max59 = float(c55_excess.max())\n'
                '            if review59 is None or n55_bad != review59[0] or observed_max59 > review59[1]:\n'
                '                raise SystemExit(f"REFUSED v55: {n55_bad} lone prepared-start cells exceed local ceiling; max {observed_max59:.4f} m")\n'
                '            print("v59 author-directed review exception: " + json.dumps(\n'
                '                dict(observed_cells=n55_bad, observed_max_m=round(observed_max59, 4),\n'
                '                     allowed_cells=review59[0], allowed_max_m=review59[1],\n'
                '                     terrain_accepted=False, gis_ready=False), sort_keys=True), flush=True)\n'
                '        elif review59 is not None:\n'
                '            raise SystemExit("REFUSED v59: configured review exception not observed")\n'
                '        lcc_rep55 = dict(enabled=True, inspected_cells=int(c55_mask.sum()),\n'
                '                         changed_start_cells=int(lcc_aff55.sum()) if lcc_aff55 is not None else 0,\n'
                '                         ceiling_excess_cells=n55_bad,\n'
                '                         maximum_excess_m=round(float(c55_excess.max()), 4) if n55_bad else 0.0,\n'
                '                         review_exception=(dict(allowed_cells=review59[0],\n'
                '                             allowed_max_m=review59[1], author_review_only=True)\n'
                '                             if review59 is not None else None), tolerance_m=0.001)')
    body = once(body,
                'gates=g, all_green=all(g.values()) and a.prefix_steps is None, tile_ledger=ledger)',
                'gates=g, all_green=all(g.values()) and a.prefix_steps is None and not (lcc_rep55 and lcc_rep55["review_exception"]), tile_ledger=ledger)')
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage D v59 exists with different content")
    else:
        with TARGET.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
