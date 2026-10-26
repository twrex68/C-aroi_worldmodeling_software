"""Add a report-only local-ceiling refusal trace to installed Stage D v56.

REUSE CHECK: v56 owns the local cone, family roughness and guard; H7 v4 owns
later shape assessment. This extends the same Stage D line and writes no
terrain or altered ceiling. It reports only when the existing guard refuses.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v56.py"
TARGET = HERE / "l3_mountain_lem_v57.py"
EXPECTED = "59379198413ad1664b56a9ade3d4024f8e72c31e3070e99fa7305dbbf5f88f7e"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: Stage D v56 trace anchor changed: " + old[:80])
    return body.replace(old, new, 1)


TRACE = '''        if n55_bad:
            if a.lone_ceiling_trace:
                bad57 = np.zeros((H, W), bool)
                bad57[c55_mask] = c55_excess > 1e-3
                by57, ncomp57 = ndimage.label(cls == 5, np.ones((3, 3), bool))
                ids57 = np.unique(by57[bad57])
                boxes57 = ndimage.find_objects(by57)
                excess57 = zs[bad57].astype(np.float64) - ceil[bad57]
                ys57, xs57 = np.nonzero(bad57)
                order57 = np.argsort(excess57)[::-1][:12]
                samples57 = [dict(y=int(ys57[k] + y0w), x=int(xs57[k] + x0w),
                                  excess_m=round(float(excess57[k]), 4),
                                  component=int(by57[ys57[k], xs57[k]]),
                                  family=int(fam[ys57[k], xs57[k]])) for k in order57]
                rows57 = []
                for ident57 in ids57:
                    sl57 = boxes57[int(ident57) - 1]
                    lm57 = by57[sl57] == ident57
                    local_bad57 = bad57[sl57] & lm57
                    def crest57(surface57):
                        cy57, cx57 = np.unravel_index(
                            np.argmax(np.where(lm57, surface57[sl57], -np.inf)), lm57.shape)
                        return dict(y=int(cy57 + sl57[0].start + y0w),
                                    x=int(cx57 + sl57[1].start + x0w),
                                    above_ceiling=bool(local_bad57[cy57, cx57]))
                    rows57.append(dict(component=int(ident57), bad_cells=int(local_bad57.sum()),
                                       source_crest=crest57(z_rec), prepared_crest=crest57(zs)))
                rough57 = (dom & (fam == 5) & ~((upl > 0) if upl is not None else False))
                if ps_rel is not None:
                    rough57 &= ~ps_rel
                trace57 = dict(schema="lone-ceiling-refusal-trace-v1", bad_cells=n55_bad,
                               max_excess_m=round(float(excess57.max()), 4),
                               median_excess_m=round(float(np.median(excess57)), 4),
                               family5_overlap=int((bad57 & rough57).sum()),
                               cone_changed_overlap=int((bad57 & lcc_aff55).sum()) if lcc_aff55 is not None else 0,
                               affected_components=len(rows57), components=rows57[:40],
                               components_truncated=max(0, len(rows57) - 40), samples=samples57)
                print("v57 local-ceiling refusal trace: " + json.dumps(trace57, sort_keys=True), flush=True)
            raise SystemExit(f"REFUSED v55: {n55_bad} lone prepared-start cells exceed local ceiling")'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: Stage D v56 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, '#!/usr/bin/env python3\n',
                '#!/usr/bin/env python3\n'
                '# REUSE CHECK: Stage D v56 owns the local cone, roughness and\n'
                '# refusal guard. v57 adds opt-in report-only evidence.\n')
    body = once(body,
                '    ap.add_argument("--lone-cone-local-ceiling", action="store_true", help="v55: cap plateau-lone cone start at each cell local ceiling (off = v54 bit-exact)")',
                '    ap.add_argument("--lone-cone-local-ceiling", action="store_true", help="v55: cap plateau-lone cone start at each cell local ceiling (off = v54 bit-exact)")\n'
                '    ap.add_argument("--lone-ceiling-trace", action="store_true", help="v57: report bounded evidence on existing guard refusal; no terrain change")')
    body = once(body,
                '        if n55_bad:\n'
                '            raise SystemExit(f"REFUSED v55: {n55_bad} lone prepared-start cells exceed local ceiling")',
                TRACE)
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: Stage D v57 exists with different content")
    else:
        with TARGET.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
