"""Repair unknown district admission in the existing family/Stage F line.

REUSE CHECK: carve_families_v2.recipe_for silently returns class zero for
unknowns. Stage F v16.recipe_fields indexes a 17-entry LUT directly, so negative
codes silently select another class. Extend these exact parents. Known recipe
values and numerical kernels remain unchanged; this does not implement the
pending Earth-conditioned 250 m solver or authorize historical launchers.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1]
def read(name,digest):
    b=(here/name).read_bytes();assert hashlib.sha256(b).hexdigest()==digest
    return b.decode('utf-8')
def write(name,body):
    ast.parse(body);p=here/name;b=body.encode('utf-8')
    if p.exists():assert p.read_bytes()==b,'preserve existing generation'
    else:p.write_bytes(b)
    print(name,hashlib.sha256(b).hexdigest())
f=read('cearoi_carve_families_v2.py','19a4745ea5e50856fa9a4391cda3911295d2ff38ed7f4088711506e76dd107a9')
old='    return dict(CLASS_RECIPE.get(int(class_code), CLASS_RECIPE[0]))'
new='''    # ALL terrain types/families require 6-12 qualified varied Earth
    # references per affected subclass before shaping and after saved output.
    # These historical scalar recipes are not a qualified reference bank.
    # Class zero is the explicitly retained neutral recipe, never an unknown.
    from numbers import Integral
    if isinstance(class_code, bool) or not isinstance(class_code, Integral):
        raise ValueError('District class must be an explicit integer code')
    if int(class_code) not in CLASS_RECIPE:
        raise ValueError('Unknown district class: ' + str(class_code))
    return dict(CLASS_RECIPE[int(class_code)])'''
assert f.count(old)==1;write('cearoi_carve_families_v3.py',f.replace(old,new))
p=read('l3_plains_stage_v16.py','a18ecd9ad22698cad5b0ae4b216fa4411087cd22d7505583554b179c3e28d02c')
body=p.replace('cearoi_carve_families_v2','cearoi_carve_families_v3')
needle='def recipe_fields(dist_px, cls, protect):\n'
insert='''    # ALL terrain families/subclasses: 6-12 qualified varied high-fidelity
    # Earth examples before shaping and after saved output; adapted structures,
    # not copies. A district code is not a geological/process-history inference.
    if dist_px.shape != cls.shape or protect.shape != cls.shape or cls.ndim != 2:
        raise ValueError('District/partition/protection registration differs')
    if dist_px.dtype.kind not in 'iu' or not np.isin(dist_px,list(FAM.CLASS_RECIPE)).all():
        raise ValueError('Unknown or noninteger district cells; no default recipe')
    if cls.dtype.kind not in 'iu' or not np.isin(cls,list(CLS.values())).all():
        raise ValueError('Unknown or noninteger partition cells')
    if protect.dtype.kind != 'b':
        raise ValueError('Protection mask must be boolean')
'''
assert body.count(needle)==1;body=body.replace(needle,needle+insert)
# Latest direct entry remains closed until actual fine-grid seed/lifecycle work
# is implemented and independently qualified. Helpers can be checked read-only.
needle='def main():\n'
hold='''    raise RuntimeError('EARTH REFERENCE HOLD: qualified subclass banks, source-conditioned 250 m shaping and production lifecycle remain pending')
'''
assert body.count(needle)==1;body=body.replace(needle,needle+hold)
before={n.name:ast.dump(n) for n in ast.parse(p).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(before[k]==after[k] for k in before if k not in ('recipe_fields','main'))
write('l3_plains_stage_v17.py',body)
