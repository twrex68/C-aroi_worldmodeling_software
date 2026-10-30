"""Opt-in selected-lone carving using the existing family-carve operands.
REUSE CHECK: v62 owns carving, full-source planning and dependency reuse.
Extend its operand selector; do not create a separate terrain solver.
Derivation/limits: LP_POST_REVIEW_REPAIR_SCOPE_2026-10-28.md, 30 October.
"""
import ast,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
def main():
    raw=(HERE/'l3_mountain_lem_v62.py').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='05aee67b69f48b16c8669918b7bf3d24c2ca6c87be1b549aa8d40f1fe6b485a2'
    parent=raw.decode('utf-8').replace('\r\n','\n');body=parent;edits=[]
    def once(old,new):
        nonlocal body
        assert body.count(old)==1,old[:70]
        body=body.replace(old,new,1);edits.append((old,new))
    once('#!/usr/bin/env python3\n','#!/usr/bin/env python3\n# REUSE CHECK: v63 scopes existing family-carve operands by complete lone ID.\n# Off is the v62 scientific path; changed inputs require full-source dependency planning.\n')
    once('    a = ap.parse_args()\n','    ap.add_argument("--lone-carve", nargs="+", default=[], help="v63: complete lone ID:ACC_KM2:D_MULT:K_SCALE; full sheet and dependency plan required")\n    a = ap.parse_args()\n'
        '    if a.lone_carve and (a.window or not (a.tile_plan_ref or a.plan_only)):\n'
        '        ap.error("--lone-carve requires full sheet and --tile-plan-ref or --plan-only")\n')
    anchor='    # ---- v12: TRANSIENT UPLANDS (R94/R95/R98: raise the surface, then carve into it) ------------------------------------\n'
    once(anchor,'''    lone_carve63 = []
    if a.lone_carve:
        lab63, n63 = ndimage.label(cls == 5, np.ones((3, 3), bool))
        accf = accf.astype(np.float32).copy(); dmf = dmf.astype(np.float32).copy(); km = km.astype(np.float32).copy()
        seen63 = set()
        for spec63 in a.lone_carve:
            parts63 = spec63.split(':')
            if len(parts63) != 4:
                raise SystemExit('REFUSED v63: expected ID:ACC_KM2:D_MULT:K_SCALE')
            ident63 = int(parts63[0]); acc63, dm63, k63 = map(float, parts63[1:])
            if ident63 in seen63 or not 1 <= ident63 <= n63 or not all(np.isfinite(v) and v > 0 for v in (acc63, dm63, k63)):
                raise SystemExit('REFUSED v63: duplicate/missing lone or invalid carving operands')
            seen63.add(ident63)
            mask63 = (lab63 == ident63) & dom & ~prot
            if not mask63.any():
                raise SystemExit('REFUSED v63: selected lone has no eligible cells')
            yy63, xx63 = np.nonzero(lab63 == ident63)
            row63 = dict(lone=ident63, complete_cells=int(len(yy63)), eligible_cells=int(mask63.sum()),
                         bbox=[int(yy63.min()),int(xx63.min()),int(yy63.max()+1),int(xx63.max()+1)],
                         acc_km2=acc63, d_mult=dm63, k_scale=k63,
                         before={k:[float(v[mask63].min()),float(v[mask63].max())] for k,v in (('accf',accf),('dmf',dmf),('km',km))})
            accf[mask63] = acc63; dmf[mask63] = dm63; km[mask63] *= k63
            lone_carve63.append(row63)
        del mask63, yy63, xx63
''' + anchor)
    anchor='    # ---- v35 (R108-4): THE TILE PLAN.'
    start=body.index(anchor);old=body[start:body.index('\n',start)+1]
    once(old,'''    if a.lone_carve:
        for row63 in lone_carve63:
            mask63 = (lab63 == row63['lone']) & dom & ~prot
            row63['effective'] = {k:[float(v[mask63].min()),float(v[mask63].max())] for k,v in (('accf',accf),('dmf',dmf),('km',km))}
        del lab63, mask63
''' +old)
    once('    if a.lone_core_target:\n        report["lone_core_target_v62"]',
         '    if a.lone_carve:\n        report["lone_carve_v63"] = dict(rows=lone_carve63, reuse_rule="full-source dependency hashes; no signature waiver")\n    if a.lone_core_target:\n        report["lone_core_target_v62"]')
    ast.parse(body)
    reverse=body
    for old,new in reversed(edits):reverse=reverse.replace(new,old,1)
    assert reverse==parent
    target=HERE/'l3_mountain_lem_v63.py'
    if target.exists():assert target.read_text(encoding='utf-8')==body
    else:
        with target.open('x',encoding='utf-8',newline='\n') as f:f.write(body)
    print(target.name,hashlib.sha256(target.read_bytes()).hexdigest())
if __name__=='__main__':main()
