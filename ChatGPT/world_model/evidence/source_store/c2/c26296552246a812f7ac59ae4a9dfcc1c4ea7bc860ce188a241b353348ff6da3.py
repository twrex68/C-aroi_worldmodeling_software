"""Certify source neighbours and modifier scope for the Saral valley region."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import carrand_source_context_v1 as stream
import inspect_carrand_source_support_v1 as crops
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/saral_source_neighbours_v1.json'

def worker(report):
    p=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in p['inputs'].items()}
    for k,path in paths.items():assert file_identity(path)['sha256']==p['inputs'][k]['sha256'],k
    c=load_json(paths['margin_context']);b=c['native_bbox'];h,w=c['native_shape'];px=(c['dy_km']+c['dx_km'])/2
    summary,aa=stream.scan(paths['partition'],paths['z13'],paths['reference'],[b],[0,h,0,w],64);a=aa[0];del aa
    old=load_json(paths['original_context']);checks={}
    for k,stats in summary['components'].items():
        prior={r['label']:r for r in old['components'][k]['records']}
        checks[k+'_global_metadata_replayed']=all(r==prior[r['label']] for r in stats['records'] if r['label'] in prior)
    ranges={};s=stream.Members(dict(cls=(paths['partition'],'cls'),owner=(paths['ranges'],'owner')))
    localowner=crops.member_crops(paths['ranges'],'owner',[b])[0];needed=set(map(int,np.unique(localowner[a['cls']==4])))
    for y0 in range(0,h,64):
        q=s.rows(min(64,h-y0))
        for rid in needed:
            yy,xx=np.nonzero((q['cls']==4)&(q['owner']==rid));yy+=y0
            if not len(yy):continue
            bb=[int(yy.min()),int(yy.max()+1),int(xx.min()),int(xx.max()+1)]
            if rid not in ranges:ranges[rid]=dict(range_id=rid,cells=0,bbox=bb)
            r=ranges[rid];r['cells']+=len(yy);o=r['bbox'];r['bbox']=[min(o[0],bb[0]),max(o[1],bb[1]),min(o[2],bb[2]),max(o[3],bb[3])]
    s.close();fjord=crops.member_crops(paths['fjord_districts'],'lp',[b])[0];checks['no_fjord_region_neighbours']=not bool(fjord.any())
    regions=load_json(paths['regional_support']);overlap=[r['id'] for r in regions['all_region_bounds'] if stream.overlaps(b,r['native_bbox'])]
    checks['no_authored_regional_support_neighbours']=not overlap
    # Bound the entire finite Gaussian and 80 km seed neighbourhood used by
    # the lone-cluster operator. With no lone in that box, its support is zero.
    halo=int(4*(45/px)+.5)+int(np.ceil(80/px))+1;lb=[b[0]-halo,b[1]+halo,b[2]-halo,b[3]+halo]
    lc=crops.member_crops(paths['partition'],'cls',[lb])[0];checks['no_lone_cluster_seed_support']=not bool(np.any(lc==5))
    inv=load_json(paths['inventory']);eligible_rows=[r for r in inv['islands'] if r['sheet']=='lp'];bodies=[]
    for key in ['legacy_land','inventory_land']:
        stats=summary['components'][key];selected=set(map(int,np.unique(a[key+'_label'])))-{0}
        for r in stats['records']:
            if r['label'] not in selected:continue
            if key=='legacy_land':excluded=r['px']>stats['pixels']/2 or r['px']<12
            else:excluded=r['px']<3 or all(abs(r['px']-q['px'])>.05*max(q['px'],1) for q in eligible_rows)
            checks[key+'_'+str(r['label'])+'_not_island_upland']=excluded;bodies.append(dict(kind=key,label=r['label'],cells=r['px'],excluded=excluded))
    args=load_json(paths['args'])['sheets']['lp']['stageC']['args'];checks['no_random_canyon_operator']='--canyons' not in args;checks['no_pass_cells']=not bool(np.any(a['cls']==7))
    checks['no_local_lone_or_hill_stamps']=not bool(np.isin(a['cls'],[5,6]).any())
    a['owner']=localowner
    dest=report.parent/'SARAL_SOURCE_NEIGHBOURS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**a,native_bbox=np.array(b))
    rec=report.parent/'SARAL_SOURCE_NEIGHBOURS_v1.json';out=dict(inputs=p['inputs'],native_bbox=b,native_shape=[h,w],components=summary['components'],ranges=list(ranges.values()),checks=checks,passed=all(checks.values()),payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),lone_seed_bbox=lb,regional_overlaps=overlap,island_exclusions=bodies,scope='Complete primitive and global component support for final source blending. Claimed absence of later modifiers is gated; no substitution from evolved historical terrain.')
    write_new_json(rec,out);write_new_json(report,dict(passed=out['passed'],checks=checks,ranges=out['ranges'],regional_overlaps=overlap,control=dict(path=rec.relative_to(ROOT).as_posix(),**file_identity(rec))))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(stream.__file__),Path(crops.__file__)]))
