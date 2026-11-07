"""Extend existing inspector16/novelty2; never turn a red gate green.
REUSE CHECK: original same-layout inspector and saved-output novelty reader.
This reproduces the exact diagnostic versions used on the preserved output.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'_scratch'
s=(p/'earth_source_inspection_20261031_v16.py').read_text(encoding='utf-8')
s=s.replace("ap.add_argument('--fine-pilot-review',required=True);", "ap.add_argument('--fine-pilot-review',required=True);ap.add_argument('--diagnostic-terminal-failure',action='store_true');")
s=s.replace("        checks['transfer']=S.verify_drainage_transfer(base,z,valid,free,metric)","""        try:
            checks['transfer']=S.verify_drainage_transfer(base,z,valid,free,metric)
        except ValueError as exc:
            if not a.diagnostic_terminal_failure or not str(exc).startswith('Changed terminal transfer for '):raise
            checks['transfer']=dict(passed=False,error=str(exc),diagnostic_only=True)
        assert np.array_equal(z[valid&~free],base[valid&~free])""")
s=s.replace('    comparisons=[];arrays={};bands=',"    if a.diagnostic_terminal_failure:draw.text((560,420),'DIAGNOSTIC ONLY: DRAINAGE RED / NOT ACCEPTANCE',font=font,fill='#c00000')\n    comparisons=[];arrays={};bands=")
s=s.replace("receipt=dict(status='MATCHED_FINE_COMPARISON_PENDING_VISUAL_REVIEW'","receipt=dict(status=('DIAGNOSTIC_RED_DRAINAGE_NOT_ACCEPTANCE' if a.diagnostic_terminal_failure else 'MATCHED_FINE_COMPARISON_PENDING_VISUAL_REVIEW')")
t=(p/'earth_fine_pilot_novelty_20261101_v2.py').read_text(encoding='utf-8')
t=t.replace('a=ap.parse_args();',"ap.add_argument('--comparison');a=ap.parse_args();")
t=t.replace("matched=json.loads((generation/'comparison/READBACK.json').read_text());", "matched=json.loads((Path(a.comparison) if a.comparison else generation/'comparison/READBACK.json').read_text(encoding='utf-8')); ")
for name,code in [('earth_source_inspection_20261031_v17.py',s),('earth_fine_pilot_novelty_20261101_v3.py',t)]:
 ast.parse(code);dest=p/name
 if dest.exists():assert dest.read_text(encoding='utf-8')==code
 else:dest.write_text(code,encoding='utf-8')
 print(name)
