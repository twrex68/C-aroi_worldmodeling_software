"""Replay boundary admission at the original uncovered target point.
Fresh geometry/sampling/ownership are unchanged. Source-centre registration
and boundary eligibility are distinct coordinates; replay must retain both.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v114.py').read_text(encoding='utf-8');text=old
text=text.replace('def geometry(unit,quarter,point,shift,context_only=False):','def geometry(unit,quarter,point,shift,context_only=False,context_point=None):',1)
needle='            if min(point[0]-2,h-3-point[0])>ry and min(point[1]-2,w-3-point[1])>rx:return None'
assert text.count(needle)==1;text=text.replace(needle,'            admission=point if context_point is None else context_point\n            if min(admission[0]-2,h-3-admission[0])>ry and min(admission[1]-2,w-3-admission[1])>rx:return None',1)
needle="geom=geometry(unit,quarter,prior['centre_yx'],(0,0),not prior['complete_core'])"
assert text.count(needle)==1;text=text.replace(needle,needle[:-1]+',context_point=point)',1)
# Prove that undoing only this recovery-coordinate correction recovers the
# complete previous producer AST; no fresh-terrain formula was changed.
back=text.replace('context_only=False,context_point=None):','context_only=False):',1)
back=back.replace('            admission=point if context_point is None else context_point\n','',1).replace('min(admission[0]-2,h-3-admission[0])>ry and min(admission[1]-2,w-3-admission[1])>rx','min(point[0]-2,h-3-point[0])>ry and min(point[1]-2,w-3-point[1])>rx',1)
back=back.replace(',context_point=point)',')',1);assert ast.dump(ast.parse(back))==ast.dump(ast.parse(old))
dest=p/'l3_plains_stage_v115.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
