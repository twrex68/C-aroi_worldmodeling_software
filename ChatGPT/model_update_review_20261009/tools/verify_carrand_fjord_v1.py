"""Complete-reference geometry and independent saved fjord-field checks."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator
import carrand_fjord_source_v1 as adapter
import carrand_source_context_v1 as context
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_fjord_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(paths[k]) for k in ('geometry','fields','prior','support','noise','starts','context','provinces')}
    checks=[]
    def check(name,value,**more):checks.append(dict(check=name,passed=bool(value),**more))
    for shape in [(151,223),(223,151)]:
        y,x=np.indices(shape);mask=((y-shape[0]*.4)/(shape[0]*.3))**2+((x-shape[1]*.5)/(shape[1]*.4))**2<1.
        yy,xx=np.nonzero(mask);gy=2.+np.arange(shape[0])*.0008;gx=1.7-np.arange(shape[0])*.0005
        Y,X=yy*gy[yy],xx*gx[yy];mu=np.array([Y.mean(),X.mean()]);C=np.cov(np.vstack([Y-mu[0],X-mu[1]]));ev,evec=np.linalg.eigh(C);e=evec[:,np.argmax(ev)]
        e=np.array([0.,1.]) if abs(e[1])>=abs(e[0]) else np.array([-1.,0.]);p=(Y-mu[0])*e[0]+(X-mu[1])*e[1]
        lo,hi=np.percentile(p,[1,99]);cen=.5*(lo+hi);half=max(hi-cen,cen-lo,1.)
        def iterator():
            for y0 in range(0,shape[0],17):
                take=(yy>=y0)&(yy<y0+17)
                if take.any():yield yy[take],xx[take]
        result=adapter.snapped_axis(iterator,gy,gx,len(yy));t=adapter.coordinate_t(result,gy,gx,[0,shape[0],0,shape[1]])[mask]
        expected=np.clip((p-cen)/half,-1.,1.).astype(np.float32)
        check('whole_axis_'+str(shape),np.array_equal(t,expected),max_abs=float(np.max(np.abs(t-expected))))
        # Exercise both global edges and interior strip seams against the full
        # original Gaussian; the temporary primitive fixture is retained.
        cls=np.where(mask,5,12).astype(np.uint8);cls[:7,:11]=6
        fixture=report.with_name('density_'+str(shape[0])+'.npz')
        with fixture.open('xb') as f:np.savez_compressed(f,cls=cls)
        sigma=7.13;full=ndi.gaussian_filter(np.isin(cls,(5,6)).astype(np.float32),sigma)
        values,peak=adapter.density_windows(fixture,shape,sigma,[[0,shape[0],0,shape[1]]],rows=19)
        check('whole_density_'+str(shape),np.array_equal(full,values[0]) and peak==float(full.max()))
    support=docs['support'];geom=docs['geometry'];h,w=support['native_shape'];dy,dx=docs['provinces']['dy_km'],docs['provinces']['dx_km']
    gy,gx=adapter.metric_rows(paths['transform'],paths['erosion_metric'],(h,w))
    native=adapter.snapped_axis(lambda:adapter.district_points(paths['partition'],paths['districts'],1,rows=113),gy,gx,support['complete_regions'][0]['cells'])
    check('native_axis_independent_strips',native['axis']==geom['axis']['axis'] and max(abs(a-b) for a,b in zip(native['percentile_1_99_km'],geom['axis']['percentile_1_99_km']))<=1e-8)
    boxes=[r['bbox'] for r in geom['windows']];density,peak=adapter.density_windows(paths['partition'],(h,w),15./((dy+dx)/2.),boxes,rows=193)
    check('native_density_alternate_strips',peak==geom['stamp_density_global_max'] and all(np.array_equal(v/max(peak,1e-6),families.payload(r)['stamp_density_normalized']) for v,r in zip(density,geom['windows'])))
    for row in docs['fields']['windows']:
        name=row['id'];a=families.payload(row);before=families.payload(next(r for r in docs['prior']['windows'] if r['id']==name));raw=families.payload(next(r for r in docs['context']['windows'] if r['id']==name));sup=families.payload(next(r for r in support['windows'] if r['id']==name));fj=sup['eligible_fjord']
        check(name+'_other_fields_exact',all(np.array_equal(v[~fj],a[k.replace('_before_uplands','_before_lone_clusters')][~fj]) for k,v in before.items() if k!='native_bbox'))
        check(name+'_registration',np.array_equal(a['native_bbox'],before['native_bbox']))
        check(name+'_lone_targets',np.array_equal(a['lone_target_before_lone_clusters'][raw['cls']==5],before['ceiling_before_uplands'][raw['cls']==5]))
        check(name+'_fjord_types',np.array_equal(a['upl_type_before_lone_clusters'],fj.astype(np.uint8)))
        if not fj.any():continue
        g=families.payload(next(r for r in geom['windows'] if r['id']==name));n=families.payload(next(r for r in docs['noise']['windows'] if r['id']==name));seed=families.payload(next(r for r in docs['starts']['windows'] if r['id']==name))['seed_noise']
        t=g['t'].astype(float);wt=g['w'].astype(float);ref=raw['reference'].astype(float)
        mean=PchipInterpolator([0.,1./3.,1.],[2000.,1500.,700.])(abs(t));peakfield=PchipInterpolator([0.,1./3.,1.],[2500.,2000.,1000.])(abs(t))
        cr=np.interp(g['water_distance_km'],[0.,1.,3.5,7.5,15.,30.],[30.,110.,427.,653.,914.,1165.])/1165.
        carve=families.source_api(paths['source'])['CARVE'][8]
        expect=dict(u=wt*cr*(.8+.2*n['fjord'].astype(float))+.25*wt*g['stamp_density_normalized'].astype(float),
            k=carve[5]*(1.+.15*n['fjord_k'].astype(float)),acc_crit_km2=np.full(fj.shape,carve[0]),d_mult=np.full(fj.shape,carve[1]),
            z_start=ref+5.*seed.astype(float),upl_mean=wt*mean+(1.-wt)*ref,upl_peak=np.maximum(wt*peakfield+(1.-wt)*(ref+100.),ref+50.),
            upl_group=g['region'].astype(np.int32)*64+np.clip(((g['t']+1.)/2.*32).astype(np.int32),0,31),family=np.full(fj.shape,8))
        expect['ceiling']=expect['upl_peak']
        for key,value in expect.items():
            err=float(np.max(np.abs(a[key+'_before_lone_clusters'][fj].astype(float)-value[fj])))
            tol=.001 if key in ('z_start','upl_mean','upl_peak','ceiling') else 2e-6
            check(name+'_independent_'+key,err<=tol,max_abs=err,tolerance=tol)
        check(name+'_fjord_domain_not_plain_or_water',not np.any((raw['lake_id']>0)[fj]) and not np.any(a['source_protect'][fj]))
    check('incomplete_state_explicit',docs['fields']['fjord_branch_complete_for_windows'] and not docs['fields']['fresh_stage_c_complete'] and not docs['fields']['terrain_adopted'])
    for k,p in paths.items():check('unchanged_'+k,file_identity(p)['sha256']==cfg['inputs'][k]['sha256'])
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,inputs=cfg['inputs'],
        verified_fjord_cells=6222,complete_stage_c_verified=False,terrain_adopted=False))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(adapter.__file__),Path(context.__file__),Path(families.__file__),Path(adapter.geometry.__file__),Path(adapter.metric.__file__))))
