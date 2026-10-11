"""Prepare complete LP lone-cluster identity and native memberships."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_lone_membership_v1 as adapter
import carrand_source_context_v1 as context
import build_carrand_families_v1 as families
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_lone_membership_v1.json'


class ArraySource:
    def __init__(self,values):self.values=values;self.shape=values['cls'].shape;self.y=0
    def rows(self,n):out={k:v[self.y:self.y+n] for k,v in self.values.items()};self.y+=n;return out
    def close(self):
        if self.y!=self.shape[0]:raise ValueError('Incomplete fixture scan')


def fixture():
    shape=(255,389);yy,xx=np.indices(shape);cls=np.full(shape,12,np.uint8)
    for y,x in [(69,60),(75,94),(174,204),(185,342)]:cls[(yy-y)**2+(xx-x)**2<12**2]=5
    cls[150:211,145:174]=4;cls[:,0]=1;lake=np.zeros(shape,np.int32);lake[70:100,75:80]=1
    protect=np.zeros(shape,np.uint8);protect[120:140,150:175]=4;district=np.zeros(shape,np.uint8);district[:,290:]=1
    return dict(cls=cls,lake_id=lake,protect=protect,district=district)


def original(values,px):
    cls=values['cls'];lone=cls==5;ranges=cls==4;land=~np.isin(cls,(0,1,2))&(values['lake_id']==0)
    seed=lone|(ranges&(ndi.distance_transform_edt(~lone)*px<=80.));mem=ndi.gaussian_filter(seed.astype(np.float32),45./px)
    lab,n=ndi.label((mem>.06)&land,np.ones((3,3),bool));ll,nl=ndi.label(lone,np.ones((3,3),bool))
    pairs=np.unique(np.stack([lab[lone],ll[lone]]),axis=1);pairs=pairs[:,pairs[0]>0];counts=np.bincount(pairs[0],minlength=n+1)
    near=np.asarray(ndi.minimum(ndi.distance_transform_edt(~ranges)*px,lab,np.arange(n+1)))<=80.
    ok=np.nonzero((counts>=2)|((counts>=1)&near))[0];ok=ok[ok>0]
    p=((values['protect']&np.uint8(0xBF))>0)|np.isin(cls,(0,1,2,3))|(values['lake_id']>0)
    eligible=np.isin(lab,ok)&land&~p&~np.isin(cls,(4,5))&np.isin(cls,(6,8,9,12))&(values['district']==0)
    return mem,lab,np.isin(lab,ok),float(mem[eligible].max()) if eligible.any() else 0.


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    ctx=load_json(paths['context']);geom=load_json(paths['provinces']);px=(geom['dy_km']+geom['dx_km'])/2.;checks=[]
    data=fixture();expected=original(data,px)
    for rows in (19,67,192):
        stats,mem,lab,ok=adapter.scan(ArraySource(data),[[0,255,0,389]],px,rows=rows)
        passed=np.array_equal(mem[0],expected[0]) and np.array_equal(lab[0],expected[1]) and np.array_equal(ok[0],expected[2]) and stats['eligible_membership_global_max']==expected[3]
        checks.append(dict(check='whole_cluster_source_rows_'+str(rows),passed=passed))
    if not all(c['passed'] for c in checks):write_new_json(report,dict(passed=False,checks=checks));return
    source=context.Members({'cls':(paths['partition'],'cls'),'lake_id':(paths['partition'],'lake_id'),
        'protect':(paths['aux'],'protect'),'district':(paths['districts'],'lp')})
    stats,mem,labels,accepted=adapter.scan(source,[r['bbox'] for r in ctx['windows']],px)
    records=[]
    for row,m,lab,ok in zip(ctx['windows'],mem,labels,accepted):
        out=report.with_name(row['id']+'_lone_membership.npz')
        with out.open('xb') as f:np.savez_compressed(f,membership=m,candidate_component=lab,accepted_cluster=ok,native_bbox=np.array(row['bbox'],np.int32))
        records.append(dict(id=row['id'],bbox=row['bbox'],accepted_support_cells=int(ok.sum()),candidate_ids=np.unique(lab[lab>0]).tolist(),payload=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_LONE_MEMBERSHIP_v1.json')
    write_new_json(out,dict(inputs=cfg['inputs'],windows=records,checks=checks,**stats,
        scope='Complete native candidate/lone connectivity, accepted group identities and global eligible membership normalization; no lone-cluster source fields yet.',fresh_stage_c_complete=False,terrain_adopted=False))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,membership=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(adapter.__file__),Path(context.__file__),Path(families.__file__),Path(inventory.__file__))))
