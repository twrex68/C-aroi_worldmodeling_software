"""Launcher gate: refuse a job whose declared region breaks an authored obligation. Candidate, not installed.

It sits in front of the existing supervisor. A round's run_job.ps1 would call

  python obligations_gate.py --project <root> --declaration <file> --report <owner report prefix> -- <supervisor command...>

in place of calling the supervisor directly. The gate reads the declaration, runs the registry check for each
declared region, writes <report>.obligations.json, and then either runs the command unchanged or exits 3.

Declaration (JSON), exactly one of:
  {"no_world_region": true, "reason": "Earth reference download"}          a job that touches no part of the world
  {"regions": [{"sheet": "lp", "bbox": [y0, x0, y1, x1]} or {"sheet": "lp", "instance": "LP-E024"}],
   "accept": [{"obligation_id": "OBL-...", "reason": "...", "authority": "author decision D-..."}]}

Rules:
  - No declaration: refused. A job cannot skip the gate by saying nothing.
  - "no_world_region" needs a reason of at least 12 characters. It is recorded for the audit.
  - A region on a sheet without locators yet (anything but lp in version 1) is refused unless accepted by name
    as "SHEET-NOT-COVERED:<sheet>" with a reason. That keeps other sheets from passing silently.
  - Every acceptance needs a reason and an authority. Acceptances are written to the report.
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from registry_lib import Registry, read_json  # noqa: E402

REFUSED = 3


def evaluate(project, declaration, registry_path=None):
    """Return (allowed, record). Pure function of the declaration and the registry."""
    rec = dict(schema='obligations-gate-v1', declaration=declaration, results=[], refusals=[])
    if not isinstance(declaration, dict):
        rec['refusals'].append('no declaration')
        return False, rec
    if declaration.get('no_world_region'):
        if 'regions' in declaration:
            rec['refusals'].append('declaration states both no_world_region and regions')
        if len(str(declaration.get('reason', '')).strip()) < 12:
            rec['refusals'].append('no_world_region needs a stated reason')
        return not rec['refusals'], rec
    regions = declaration.get('regions')
    if not regions:
        rec['refusals'].append('declaration names no region and does not state no_world_region')
        return False, rec
    accept = {}
    for a in declaration.get('accept', []):
        if len(str(a.get('reason', '')).strip()) < 12 or not str(a.get('authority', '')).strip():
            rec['refusals'].append('acceptance of %s lacks a reason or an authority' % a.get('obligation_id'))
        else:
            accept[a['obligation_id']] = a
    reg = None
    for spec in regions:
        sheet = spec.get('sheet')
        if sheet != 'lp':
            key = 'SHEET-NOT-COVERED:%s' % sheet
            if key not in accept:
                rec['refusals'].append('sheet %s has no locators in registry version 1; accept "%s" with a reason to proceed' % (sheet, key))
            rec['results'].append(dict(sheet=sheet, checked=False))
            continue
        reg = reg or Registry(project, registry_path)
        r = reg.check(spec, accept)
        r['hits'] = [dict(flag=h['flag'], obligation_id=h['obligation_id'], carrier=h['carrier'], share_of_region=h['share_of_region'])
                     for h in r['hits']]
        rec['results'].append(r)
        for b in r['blocking']:
            rec['refusals'].append('region %s overlaps %s, which the control surface does not carry' % (r['region'], b))
    return not rec['refusals'], rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', required=True)
    ap.add_argument('--declaration')
    ap.add_argument('--report', required=True)
    ap.add_argument('--registry')
    ap.add_argument('command', nargs=argparse.REMAINDER)
    a = ap.parse_args()
    decl = None
    if a.declaration and os.path.exists(a.declaration):
        decl = read_json(a.declaration)
    ok, rec = evaluate(a.project, decl, a.registry)
    rec['allowed'] = ok
    with open(a.report + '.obligations.json', 'w', encoding='utf-8') as f:
        json.dump(rec, f, indent=1)
    if not ok:
        sys.stderr.write('OBLIGATIONS GATE REFUSED:\n  ' + '\n  '.join(rec['refusals']) + '\n')
        sys.exit(REFUSED)
    cmd = a.command[1:] if a.command[:1] == ['--'] else a.command
    if not cmd:
        return
    sys.exit(subprocess.call(cmd))


if __name__ == '__main__':
    main()
