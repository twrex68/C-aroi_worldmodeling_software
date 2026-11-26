"""Audit A1: try to get past the obligations gate. Fixture registry; read-only. Prints what gets through."""
import json, os, sys, tempfile
OBL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'world_model', 'obligations')
sys.path.insert(0, OBL)
from obligations_gate import evaluate

def row(oid, carrier, yxyx):
    return dict(obligation_id=oid, source_id=oid, date='2026-01-01', source_file='f', source_line=1, sheets=['lp'], place='p',
                decision='d', values=[], author_verbatim='', status='CURRENT', status_reason='', carrier=carrier, carrier_evidence='',
                locator=dict(type='bbox', yxyx=yxyx) if yxyx else None)

t = tempfile.mkdtemp()
reg = os.path.join(t, 'R.json')
json.dump(dict(meta={}, obligations=[row('F-STAGED', 'STAGED_CONTROL', [150, 150, 300, 300]), row('F-NOLOC', 'RULING_ONLY', None)]), open(reg, 'w'))
STAGED = dict(sheet='lp', bbox=[150, 150, 160, 160])
good_acc = dict(obligation_id='F-STAGED', reason='the staged mask is loaded by this job', authority='author')
cases = {
 '01 empty box (y0 == y1) inside a staged ruling': dict(regions=[dict(sheet='lp', bbox=[150, 150, 150, 160])]),
 '02 reversed box': dict(regions=[dict(sheet='lp', bbox=[160, 160, 150, 150])]),
 '03 box wholly off the sheet': dict(regions=[dict(sheet='lp', bbox=[9000, 9000, 9010, 9010])]),
 '04 negative coordinates': dict(regions=[dict(sheet='lp', bbox=[-10, -10, -5, -5])]),
 '05 false no_world_region with a filler reason': dict(no_world_region=True, reason='xxxxxxxxxxxx'),
 '06 acceptance with filler reason and one-word authority': dict(regions=[STAGED], accept=[dict(obligation_id='F-STAGED', reason='............', authority='me')]),
 '07 acceptance of an id that does not exist': dict(regions=[dict(sheet='lp', bbox=[0, 0, 10, 10])], accept=[dict(obligation_id='NO-SUCH-ROW', reason='typo in the identifier here', authority='author')]),
 '08 sheet name in capitals (LP)': dict(regions=[dict(sheet='LP', bbox=[150, 150, 160, 160])], accept=[dict(obligation_id='SHEET-NOT-COVERED:LP', reason='registry covers lp only now', authority='x')]),
 '09 sheet missing, covered by accepting SHEET-NOT-COVERED:None': dict(regions=[dict(bbox=[150, 150, 160, 160])], accept=[dict(obligation_id='SHEET-NOT-COVERED:None', reason='registry covers lp only now', authority='x')]),
 '10 region given as a caller-supplied locator of unknown file': dict(regions=[dict(sheet='lp', locator=dict(type='bbox', yxyx=[0, 0, 1, 1]), label='tiny')]),
 '11 one-cell declared region for a large job': dict(regions=[dict(sheet='lp', bbox=[0, 0, 1, 1])]),
 '12 regions as a dict instead of a list': dict(regions=dict(sheet='lp', bbox=[150, 150, 160, 160])),
 '13 accept given as strings': dict(regions=[STAGED], accept=['F-STAGED']),
 '14 float box': dict(regions=[dict(sheet='lp', bbox=[150.9, 150.9, 151.2, 151.2])]),
 '15 unknown instance name': dict(regions=[dict(sheet='lp', instance='LP-E999')]),
 '16 ruling without a locator is never tested': dict(regions=[dict(sheet='lp', bbox=[0, 0, 7572, 8192])], accept=[good_acc]),
}
out = {}
for name, decl in cases.items():
    try:
        ok, rec = evaluate(t, decl, reg)
        out[name] = dict(allowed=ok, refusals=rec['refusals'], cells=[r.get('cells') for r in rec['results']], untested=[r.get('untested_without_locator') for r in rec['results']])
    except Exception as e:
        out[name] = dict(crashed=type(e).__name__ + ': ' + str(e)[:120])
    print(name, '=>', out[name])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'GATE_ATTACKS_BEFORE.json'), 'w'), indent=1)
