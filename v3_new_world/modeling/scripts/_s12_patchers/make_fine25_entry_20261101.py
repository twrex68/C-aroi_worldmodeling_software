"""REUSE CHECK: F74 fine_review_main, chain53 tracked lifecycle and recovery.
Parameterize retained spacing/output identity for the approved 25-m scope; the
75-m branch and numerical solver are unchanged. No new shaping method.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v74.py').read_text(encoding='utf-8')
t=s.replace("if cfg.get('scope')!='approved-75m-rolling-plains-review' or cfg.get('approved') is not True or out!=Path(cfg['output']):raise ValueError('Fine review scope/output')", "fine25=cfg.get('scope')=='approved-25m-rolling-plains-review'\n    if cfg.get('scope') not in ('approved-75m-rolling-plains-review','approved-25m-rolling-plains-review') or cfg.get('approved') is not True or out!=Path(cfg['output']):raise ValueError('Fine review scope/output')\n    if fine25 and cfg.get('fine_spacing_m')!=25.:raise ValueError('Actual retained 25m authority required')")
t=t.replace("q['cardinal_step_km_min_max'][1]>.075*(1+1e-9)","q['cardinal_step_km_min_max'][1]>(.025 if fine25 else .075)*(1+1e-9)")
t=t.replace("target=out/'terrain_75m.npz'","target=out/('terrain_25m.npz' if fine25 else 'terrain_75m.npz')")
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(s),funcs(t);assert {k for k in a if a[k]!=b[k]}=={'fine_review_main'}
(p/'l3_plains_stage_v75.py').write_text(t,encoding='utf-8',newline='\n')
s=(p/'c1_s12_medium_chain_v53.py').read_text(encoding='utf-8')
t=s.replace("if cfg.get('scope')!='approved-75m-rolling-plains-review' or cfg.get('approved') is not True:raise SystemExit('HOLD: fine scope')", "fine25=cfg.get('scope')=='approved-25m-rolling-plains-review'\n    if cfg.get('scope') not in ('approved-75m-rolling-plains-review','approved-25m-rolling-plains-review') or cfg.get('approved') is not True:raise SystemExit('HOLD: fine scope')")
t=t.replace("command=['l3_plains_stage_v58.py','--fine-review'","command=['l3_plains_stage_v75.py' if fine25 else 'l3_plains_stage_v58.py','--fine-review'")
t=t.replace("'Approved retained 75m rolling-plains GIS-seeded pilot'","('Approved retained 25m rolling-plains GIS-seeded pilot' if fine25 else 'Approved retained 75m rolling-plains GIS-seeded pilot')")
a,b=funcs(s),funcs(t);assert {k for k in a if a[k]!=b[k]}=={'_fine_plains_review'}
(p/'c1_s12_medium_chain_v54.py').write_text(t,encoding='utf-8',newline='\n')
print('F75/chain54: only scope/spacing/output identity branches changed')
