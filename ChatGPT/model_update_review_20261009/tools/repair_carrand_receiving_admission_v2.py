"""Fix the centreline-only guard using the real receiving-profile footprint."""
import ast, hashlib, json
from pathlib import Path
R=Path(__file__).resolve().parents[3];T=Path(__file__).parent;C=T.parent/'terrain_candidates_v2';P=R/'ChatGPT/world_model/profiles'
s=(T/'carrand_receiving_seals_v1.py').read_text(encoding='utf-8')
s=s.replace('import numpy as np','import numpy as np\nfrom scipy import ndimage',1)
start=s.index('def admitted_domain(')
s=s[:start]+'''def admitted_domain(sculpt, extra, protect, lone_top, release, trunk, receiving, radius, gyy, gxx):
    # Match the actual receiving-only U-profile's nearest-trunk geometry.
    seeds = trunk & receiving & (~protect | release) & ~lone_top
    covered = np.zeros(trunk.shape, bool)
    if seeds.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~seeds, sampling=(float(np.median(gyy)), float(np.median(gxx))), return_indices=True)
        yy, xx = np.indices(trunk.shape)
        distance = np.hypot((yy-iy)*gyy, (xx-ix)*gxx)
        covered = (distance < radius[iy, ix]) | seeds
    if np.any(release & (~covered | lone_top)):
        raise ValueError('Receiving profile does not cover every proposed seal cell')
    return sculpt | ((extra | release) & ~(protect & ~release) & ~lone_top)
'''
ast.parse(s)
with (T/'carrand_receiving_seals_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(s)
for source,target in [('l3_uplift_field_v27_carrand.py','l3_uplift_field_v28_carrand.py'),('l3_glacial_v13_carrand.py','l3_glacial_v14_carrand.py')]:
    s=(C/source).read_bytes().decode('utf-8').replace('import carrand_receiving_seals_v1 as RECEIVING_SEALS','import carrand_receiving_seals_v2 as RECEIVING_SEALS')
    if 'glacial' in source:
        old='RECEIVING_SEALS.admitted_domain(sculpt, ctrl_extra_domain, prot, lone_top, seal_release, ctrl_trunk, receiving_px)'
        assert s.count(old)==1
        s=s.replace(old,'RECEIVING_SEALS.admitted_domain(sculpt, ctrl_extra_domain, prot, lone_top, seal_release, ctrl_trunk, receiving_px, wkm_sum / np.maximum(wkm_cnt, 1), gyy_l, gxx_l)')
    ast.parse(s)
    with (C/target).open('x',encoding='utf-8',newline='') as f:f.write(s)
s=(T/'verify_carrand_receiving_seals_v1.py').read_text(encoding='utf-8')
s=s.replace('carrand_receiving_seals_v1 as SEALS','carrand_receiving_seals_v2 as SEALS').replace('carrand_receiving_seal_verify_v1.json','carrand_receiving_seal_verify_v2.json')
s=s.replace('RECEIVING_SEALS=SEALS)',"RECEIVING_SEALS=SEALS, wkm_sum=stamp['radius']*stamp['count'], wkm_cnt=stamp['count'])")
s=s.replace('np.zeros_like(mask), np.zeros_like(mask)))',"np.zeros_like(mask), np.zeros_like(mask), stamp['radius'], common['gyy_l'], common['gxx_l']))")
s=s.replace("'carrand_receiving_seals_v1.py'", "'carrand_receiving_seals_v2.py'").replace('actual v13','actual v14').replace('C27 whole-source','C28 whole-source')
ast.parse(s)
with (T/'verify_carrand_receiving_seals_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(s)
p=json.loads((P/'carrand_receiving_seal_verify_v1.json').read_text(encoding='utf-8'))
for key,path in dict(candidate_source=C/'l3_uplift_field_v28_carrand.py',candidate_glacial=C/'l3_glacial_v14_carrand.py').items():
    p['inputs'][key]=dict(path=path.relative_to(R).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size)
p['correction']='Require actual receiving-profile coverage, including valid channel flanks, instead of requiring every release cell to be a trunk centre.'
with (P/'carrand_receiving_seal_verify_v2.json').open('x',encoding='utf-8') as f:json.dump(p,f,indent=2);f.write('\n')
print('Prepared full-profile admission guard and new opt-in candidates')
