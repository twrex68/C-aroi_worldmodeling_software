"""Reconstruct every plain-control eligibility and calibration independently."""
from pathlib import Path
import numpy as np
import build_carrand_families_v1 as families
import inspect_carrand_source_support_v1 as reader
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_fresh_plains_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(paths[k]) for k in ('calibration','ownership','components','membership','holes')};checks=[]
    def check(n,v,**more):checks.append(dict(check=n,passed=bool(v),**more))
    saved=families.payload(docs['calibration']);raw=families.payload(docs['components']);box=docs['components']['bbox'];h,w=raw['cls'].shape;idx=saved['native_plain_index'];yy=idx//w;xx=idx%w
    with np.load(paths['scaffold'],allow_pickle=False) as f:original=f['native_plain_datum_m'];codes=f['native_plain_lake_code'];sourceidx=f['native_plain_index'];shores=f['native_shore_index'];nearest=f['native_nearest_shore_index'];margins=f['shore_margin_m']
    check('exact_control_indices_and_lake_codes',np.array_equal(idx,sourceidx) and np.array_equal(saved['native_plain_lake_code'],codes))
    order=np.argsort(shores);margin=margins[order][np.searchsorted(shores[order],nearest)].astype(float);check('shore_margins_unchanged',np.array_equal(margin,saved['shore_margin_m']))
    regional=np.zeros(raw['cls'].shape,bool)
    for name in cfg['region_inputs']:
        r=load_json(paths[name]);b=r['region']['native_bbox'];lo=[max(box[0],b[0]),min(box[1],b[1]),max(box[2],b[2]),min(box[3],b[3])]
        if lo[0]>=lo[1] or lo[2]>=lo[3]:continue
        p=ROOT/r['payload']['path']
        if file_identity(p)['sha256']!=r['payload']['sha256']:raise ValueError('Region payload changed')
        a=reader.member_crops(p,'m',[[lo[0]-b[0],lo[1]-b[0],lo[2]-b[2],lo[3]-b[2]]])[0]
        regional[lo[0]-box[0]:lo[1]-box[0],lo[2]-box[2]:lo[3]-box[2]]|=a>.01
    eligible=[]
    for rec in docs['ownership']['islands']:
        if not rec['eligible']:continue
        comp=next(r for r in docs['components']['components']['inventory_land']['records'] if r['label']==rec['body']);b=comp['bbox'];sl=(slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2]));c=raw['cls'][sl]
        free=(raw['inventory_land_label'][sl]==rec['body'])&~raw['source_protect'][sl]&np.isin(c,(6,8,9,11,12))&(raw['lake_id'][sl]==0)
        # Contract skips protected/kept-fjord/bound-region cells. All relevant
        # islands are complete lake islands, so none is in the plain-kept pool.
        remainder=free & ~((raw['fjord_district'][sl]>0)&np.isin(c,(6,8,9,11,12))) & ~(regional[sl]&np.isin(c,(6,8,9,12)))
        count=int(remainder.sum());expected=count if count>=3 else 0;check('island_'+str(rec['body'])+'_complete_free_count',expected==rec['new_contract_cells'],cells=count)
        if count>=3:eligible.append(rec['body'])
    c=raw['cls'][yy,xx];free=~raw['source_protect'][yy,xx]&(raw['lake_id'][yy,xx]==0)&(c==12)
    reg=regional[yy,xx];fj=raw['fjord_district'][yy,xx]>0;isl=np.isin(raw['inventory_land_label'][yy,xx],eligible);del regional,raw
    def member(doc,key):
        p=ROOT/doc['payload']['path']
        if file_identity(p)['sha256']!=doc['payload']['sha256']:raise ValueError('Dependent payload changed')
        with np.load(p,allow_pickle=False) as f:a=f[key]
        return a[yy,xx]
    lc=member(docs['membership'],'accepted_cluster');hole=member(docs['holes'],'hole_enclosed')
    expected=(c==12)&~(free&(reg|fj|lc|isl|hole))
    with np.load(paths['mask'],allow_pickle=False) as f:expected&=f['water_feature_id'][yy,xx]==0
    with np.load(paths['crop'],allow_pickle=False) as f:expected&=f['land_final'][yy,xx]==1
    with np.load(paths['outlet_patch'],allow_pickle=False) as f:removed=f['remove_artificial_barrier']
    within=(yy>=60)&(yy<1040)&(xx>=1300)&(xx<2580);expected[within]&=~removed[yy[within]-60,xx[within]-1300]
    check('every_plain_control_fresh_eligibility',np.array_equal(expected,saved['genuine_plain_control']),controls=len(idx),genuine=int(expected.sum()))
    for rec in docs['calibration']['lakes']:
        selection=codes==rec['code'];valid=selection&expected;level=rec['lake_surface_m'];oldrise=original.astype(float)-level-margin
        scale=(35-float(margin[valid].sum())/int(valid.sum()))/(float(oldrise[valid].sum())/int(valid.sum()));values=level+margin[selection]+scale*oldrise[selection]
        error=float(np.max(abs(values-saved['native_plain_datum_m'][selection])));mean=float(np.mean(saved['native_plain_datum_m'][valid]))
        check(rec['lake']+'_independent_calibration',error<1e-8 and abs(mean-level-35)<1e-8 and int(valid.sum())==rec['plain_control_cells'],max_abs_m=error,mean_m=mean)
    check('four_individual_levels',len({r['lake_surface_m'] for r in docs['calibration']['lakes']})==4)
    check('no_terrain_adoption',not docs['calibration']['terrain_adopted'] and not docs['calibration']['fresh_stage_c_complete'])
    for k,p in paths.items():check('unchanged_'+k,file_identity(p)['sha256']==cfg['inputs'][k]['sha256'])
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,inputs=cfg['inputs'],terrain_adopted=False))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),Path(reader.__file__))))
