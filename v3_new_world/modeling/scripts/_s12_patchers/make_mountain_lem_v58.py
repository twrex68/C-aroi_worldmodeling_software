"""Add a report-only preparation-stage trace to installed Stage D v57.

REUSE CHECK: searched v57's refusal trace, transient pre-raise, plateau-lone
cone and family-roughness blocks. These already own the exact preparation path;
this patcher only samples that path and adds no terrain or guard operation.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v57.py"
TARGET = HERE / "l3_mountain_lem_v58.py"
EXPECTED = "fb51344fdd31bf4e455be58c1b38b0a238aa2c13e533b367d5560f33911c15f7"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: Stage D v57 attribution anchor changed: " + old[:90])
    return body.replace(old, new, 1)


ATTRIBUTION = '''                if a.lone_stage_trace:
                    c5flat58 = np.flatnonzero(trace58_c5.ravel())
                    badflat58 = np.flatnonzero(bad57.ravel())
                    pos58 = np.searchsorted(c5flat58, badflat58)
                    if not np.array_equal(c5flat58[pos58], badflat58):
                        raise SystemExit("REFUSED v58: trace class-5 indexing mismatch")
                    names58 = list(trace58_stages) + ["after_roughness"]
                    vals58 = [trace58_stages[k][pos58].astype(np.float64) for k in trace58_stages]
                    vals58.append(zs[bad57].astype(np.float64))
                    ceiling58 = ceil[bad57].astype(np.float64)
                    def row58(mask58):
                        rows58 = []
                        for name58, v58 in zip(names58, vals58):
                            ex58 = v58[mask58] - ceiling58[mask58]
                            rows58.append(dict(stage=name58, above_cells=int((ex58 > 1e-3).sum()),
                                               max_excess_m=round(float(ex58.max()), 4),
                                               median_excess_m=round(float(np.median(ex58)), 4)))
                        jumps58 = []
                        for k58 in range(1, len(vals58)):
                            prior58, cur58 = vals58[k58 - 1][mask58], vals58[k58][mask58]
                            cc58 = ceiling58[mask58]
                            delta58 = cur58 - prior58
                            jumps58.append(dict(from_stage=names58[k58 - 1], to_stage=names58[k58],
                                                increased_cells=int((delta58 > 1e-3).sum()),
                                                decreased_cells=int((delta58 < -1e-3).sum()),
                                                newly_above_cells=int(((prior58 - cc58 <= 1e-3) &
                                                                       (cur58 - cc58 > 1e-3)).sum()),
                                                max_increase_m=round(float(delta58.max()), 4)))
                        return dict(stages=rows58, transitions=jumps58)
                    labels58 = by57[bad57]
                    trace57["stage_attribution"] = dict(
                        final_bad_cells=row58(np.ones(len(badflat58), bool)),
                        affected_components=[dict(component=int(i58), bad_cells=int((labels58 == i58).sum()),
                                                  **row58(labels58 == i58)) for i58 in ids57],
                        ceiling_basis="effective in-run ceiling at existing v55 guard; metres")
                print("v57 local-ceiling refusal trace: " + json.dumps(trace57, sort_keys=True), flush=True)'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage D v57 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, '#!/usr/bin/env python3\n',
                '#!/usr/bin/env python3\n'
                '# REUSE CHECK: Stage D v57 owns the refusal trace; v58 adds\n'
                '# opt-in report-only samples of its existing preparation stages.\n')
    body = once(body,
                '    ap.add_argument("--lone-ceiling-trace", action="store_true", help="v57: report bounded evidence on existing guard refusal; no terrain change")',
                '    ap.add_argument("--lone-ceiling-trace", action="store_true", help="v57: report bounded evidence on existing guard refusal; no terrain change")\n'
                '    ap.add_argument("--lone-stage-trace", action="store_true", help="v58: report preparation stages at the existing ceiling refusal")')
    body = once(body,
                "    if upl is not None and a.upland_mode == 'transient':",
                "    trace58_c5 = (cls == 5) if a.lone_stage_trace else None\n"
                "    trace58_stages = {'initial_start': zs[trace58_c5].copy()} if a.lone_stage_trace else None\n"
                "    if upl is not None and a.upland_mode == 'transient':")
    body = once(body,
                '            zs = np.where(UM, np.maximum(zs, pre), zs).astype(np.float32)\n'
                '            # lones touching an upland stand on the plateau:',
                '            zs = np.where(UM, np.maximum(zs, pre), zs).astype(np.float32)\n'
                '            if a.lone_stage_trace:\n'
                '                trace58_stages["after_upland_raise"] = zs[trace58_c5].copy()\n'
                '            # lones touching an upland stand on the plateau:')
    body = once(body,
                '            # plateau HILLS: hill stamps touching an upland stand on the plateau',
                '            if a.lone_stage_trace:\n'
                '                trace58_stages["after_bounded_cone"] = zs[trace58_c5].copy()\n'
                '            # plateau HILLS: hill stamps touching an upland stand on the plateau')
    body = once(body,
                '    # v12: FAMILY ROUGHNESS for the families without a directional fabric',
                '    if a.lone_stage_trace:\n'
                '        trace58_stages["before_roughness"] = zs[trace58_c5].copy()\n'
                '    # v12: FAMILY ROUGHNESS for the families without a directional fabric')
    body = once(body,
                '                print("v57 local-ceiling refusal trace: " + json.dumps(trace57, sort_keys=True), flush=True)',
                ATTRIBUTION)
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage D v58 exists with different content")
    else:
        with TARGET.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
