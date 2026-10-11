"""Full-native land identities and raw predicates across the Carrand work area."""
from pathlib import Path
import numpy as np
import carrand_source_context_v1 as context
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_area_components_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    old=load_json(paths['context']);box=cfg['native_bbox'];h,w=old['native_shape'];shape=(box[1]-box[0],box[3]-box[2]);checks=[]
    builders={k:context.Components(w,[box]) for k in ('inventory_land','legacy_land')};raw=dict(cls=np.empty(shape,np.uint8),lake_id=np.empty(shape,np.int16),source_protect=np.empty(shape,bool),fjord_district=np.empty(shape,np.uint8))
    stream=context.Members({'cls':(paths['partition'],'cls'),'lake_id':(paths['partition'],'lake_id'),'protect':(paths['aux'],'protect'),'district':(paths['districts'],'lp')})
    for y in range(0,h,64):
        n=min(64,h-y);a=stream.rows(n);c=a['cls'];lk=a['lake_id'];zero=np.zeros(c.shape,np.float32)
        if lk.min()<0 or lk.max()>32767:raise ValueError('Legacy identity does not fit preserved int16 storage')
        builders['inventory_land'].add(~np.isin(c,(0,1,2,3))&(lk==0),y,zero,zero);builders['legacy_land'].add(~np.isin(c,(0,1,2))&(lk==0),y,zero,zero)
        ya,yb=max(y,box[0]),min(y+n,box[1])
        if ya<yb:
            src=(slice(ya-y,yb-y),slice(box[2],box[3]));dst=(slice(ya-box[0],yb-box[0]),slice(None))
            raw['cls'][dst]=c[src];raw['lake_id'][dst]=lk[src];raw['source_protect'][dst]=((a['protect'][src]&np.uint8(0xBF))>0)|np.isin(c[src],(0,1,2,3))|(lk[src]>0);raw['fjord_district'][dst]=a['district'][src]
    stream.close();stats={}
    for key in list(builders):
        stats[key],labs=builders[key].finish([0,h,0,w]);raw[key+'_label']=labs[0];del builders[key]
        checks.append(dict(check=key+'_global_identity_totals',passed=stats[key]['n_components']==old['components'][key]['n_components'] and stats[key]['pixels']==old['components'][key]['pixels']))
        by_id={r['label']:r for r in stats[key]['records']}
        checks.append(dict(check=key+'_complete_component_replay',passed=all(all(by_id[r['label']][k]==r[k] for k in ('px','bbox','first','sum_y','sum_x')) for r in old['components'][key]['records'])))
    for win in old['windows']:
        b=win['bbox'];sl=(slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2]));a=families.payload(win)
        checks.append(dict(check=win['id']+'_raw_replay',passed=np.array_equal(raw['cls'][sl],a['cls']) and np.array_equal(raw['lake_id'][sl],a['lake_id'])))
    path=report.with_name('CARRAND_AREA_COMPONENTS_v1.npz')
    with path.open('xb') as f:np.savez_compressed(f,**raw,native_bbox=np.array(box,np.int32))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_AREA_COMPONENTS_v1.json');write_new_json(out,dict(inputs=cfg['inputs'],bbox=box,components=stats,checks=checks,payload=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path)),scope='Global land IDs, sizes, bounds and centroids, with raw native predicates. Elevation reductions in this identity-only scan are placeholders, not terrain statistics.',fresh_stage_c_complete=False))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,components=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(context.__file__),Path(families.__file__))))
