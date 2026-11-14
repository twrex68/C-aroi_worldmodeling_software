"""Correct the prepared numerical chart to honor its existing <=50 m scope.

The proposal set east-west spacing to 50 m at the centre latitude. On the
southern rows it exceeds 50 m. Bound longitude spacing by the maximum cosine
over all retained centres; shrink only, without changing controls or recipe.
No terrain construction, new seed, extent expansion or relaxed guard.
"""
import argparse,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
import numpy as np
import l3_plains_stage_v142 as plains
from cearoi_metric_v1 import KM_PER_DEG
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
frozen=a.root/'ChatGPT/world_model/evidence/fi13/prepare_r1/out/PROPOSED_PROFILE.json'
p=json.loads(frozen.read_text(encoding='utf-8'));old=p['metric_frame'];f=dict(old)
lat=f['lat_n']-(np.arange(f['H'])+.5)*f['dlat_deg']
scale=KM_PER_DEG*1000*np.cos(np.radians(lat))
old_east=scale*f['dlon_deg']
f['dlon_deg']=float((50.-.000005)/scale.max())
assert f['dlon_deg']<old['dlon_deg'] and f['dlon_deg']/old['dlon_deg']>.999
_,g=plains.district_latlon_geometry(f,(f['H'],f['W']))
new_east=np.hypot(g['gyx'],g['gxx'])*1000
assert new_east.max()<=50.000001
p['metric_frame']=f
dest=a.out/'PROFILE.json';dest.write_text(json.dumps(p,indent=2)+'\n',encoding='utf-8')
bind=dict(passed=True,original_profile=dict(path=frozen.relative_to(a.root).as_posix(),sha256=sha(frozen)),
    corrected_profile=dict(path=dest.relative_to(a.root).as_posix(),sha256=sha(dest)),
    original_east_spacing_m=[float(old_east.min()),float(old_east.max())],
    corrected_east_spacing_m=[float(new_east.min()),float(new_east.max())],
    width_reduction_at_center_m=float((old['dlon_deg']-f['dlon_deg'])*f['W']*KM_PER_DEG*1000*math.cos(math.radians(38.))),
    changed_fields=['metric_frame.dlon_deg'],unchanged=['baseline and fixed masks','shape','latitude','seed','targets','initial/cut/grade budgets','code identities','receiving ports'],
    justification='Routine registration correction within the approved nominal-50 m bounded component; no expansion or geographic relocation. Original profile and both preflight failures retained.',
    constructor_invoked=False)
(a.out/'REGISTRATION.json').write_text(json.dumps(bind,indent=2)+'\n',encoding='utf-8')
