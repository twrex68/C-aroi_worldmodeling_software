"""Independent full-cell source-field and complete component-base replay."""
import argparse
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from inspect_carrand_source_support_v1 import member_crops
import carrand_noise_from_moments_v1 as noise
import cearoi_native_geom_v1 as geometry


def carving_constants(path):
    nodes=[n for n in ast.parse(path.read_text(encoding='utf-8')).body if isinstance(n,ast.Assign) and
        any(isinstance(t,ast.Name) and t.id in ('CARVE','SEED','NOISE_WL_KM') for t in n.targets)]
    env={};exec(compile(ast.Module(nodes,[]),str(path)+'[constants-only]','exec'),env)
    return env


def independent_aniso(shape,bearing,scale,stretch,rng):
    h,w=shape;pad=int(3*scale)+8
    base=ndi.gaussian_filter(rng.standard_normal((h+2*pad,w+2*pad)).astype(np.float32),max(scale/4,.8))
    angle=np.radians(bearing);vy,vx=-np.cos(angle),np.sin(angle)
    result=np.empty(shape,np.float32)
    # Evaluate coordinate equations in row strips; source allocates them whole.
    for start in range(0,h,47):
        y,x=np.mgrid[start:min(h,start+47),0:w].astype(np.float32)
        y-=h/2;x-=w/2
        along=y*vy+x*vx;across=-y*vx+x*vy
        result[start:start+len(y)]=ndi.map_coordinates(base,[across+h/2+pad,along/stretch+w/2+pad],order=1,mode='reflect')
    return (result-result.mean())/max(float(result.std()),1e-9)


def worker(report,profile):
    cfg=load_json(profile)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    registry=read(cfg['inputs']['registry']);bases=read(cfg['inputs']['bases']);h,w=registry['native_shape']
    recs={r['range_id']:r for r in registry['ranges']};bybase={r['range_id']:r for r in bases['ranges']}
    raw={r['range_id']:r for i in range(1,7) for r in read(cfg['inputs'][f'geometry_{i}'])['ranges']}
    prefixes=[read(cfg['inputs'][key]) for key in cfg['parts']];assert all(p['passed'] for p in prefixes)
    selected=[r for p in prefixes for r in p['ranges']]
    ids=sorted({j for r in selected for j in bybase[r['range_id']]['component_ids']})
    comps={r['label']:r for r in bases['components']['records']}
    z=np.load(ROOT/cfg['inputs']['z13']['path'],mmap_mode='r',allow_pickle=False)
    ref=np.load(ROOT/cfg['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False)
    checks={};component_points={}
    for label in ids:
        rec=comps[label];b=rec['bbox'];box=[max(0,b[0]-1),min(h,b[1]+1),max(0,b[2]-1),min(w,b[3]+1)]
        cls=member_crops(ROOT/cfg['inputs']['partition']['path'],'cls',[box])[0]
        labs,n=ndi.label(cls==4,np.ones((3,3),bool));fy,fx=divmod(rec['first'],w)
        own=labs==labs[fy-box[0],fx-box[2]];yy,xx=np.nonzero(own);gy,gx=yy+box[0],xx+box[2]
        values=np.asarray(z[gy,gx]);rf=np.asarray(ref[gy,gx])
        checks[f'component_{label}_complete_monolithic_base']=bool(len(yy)==rec['px'] and float(values.min())==rec['z13_min'] and
            float(values.max())==rec['z13_max'] and float(rf.max())==rec['reference_max'] and int(gy.sum())==rec['sum_y'] and int(gx.sum())==rec['sum_x'])
        component_points[label]=(gy*w+gx).astype(np.int32)
        del cls,labs,own,yy,xx,gy,gx,values,rf
    api=carving_constants(ROOT/cfg['inputs']['source']['path'])
    geom=read(cfg['inputs']['provinces']);px=(geom['dy_km']+geom['dx_km'])/2
    native=geometry.NativeTransform.from_json(ROOT/cfg['inputs']['transform']['path'])
    atlas={r['range_id']:r for r in read(cfg['inputs']['atlas'])['sheets']['lp']['ranges']}
    envelopes=read(cfg['inputs']['v13_report'])['envelopes']
    with np.load(ROOT/cfg['inputs']['structure']['path'],allow_pickle=False) as f:coh=f['coherence'].astype(np.float32)
    measurements=[]
    for row in selected:
        rid=row['range_id'];rec=recs[rid];b=rec['bbox']
        actual=arrays(row['payload']);base=arrays(bybase[rid]['payload']);idx=actual['native_index'];gy,gx=np.divmod(idx,w);ly,lx=gy-b[0],gx-b[2]
        assert np.array_equal(idx,base['native_index'])
        complete=True
        for label in np.unique(base['range_stamp_label']):
            own=idx[base['range_stamp_label']==label];whole=component_points[int(label)]
            pos=np.searchsorted(whole,own);complete &= bool((pos<len(whole)).all() and np.array_equal(whole[pos],own))
        checks[f'range_{rid}_every_component_assignment']=complete
        for key in ('source_protect',):assert key in actual
        bits=member_crops(ROOT/cfg['inputs']['aux']['path'],'protect',[b])[0][ly,lx]
        lake=member_crops(ROOT/cfg['inputs']['partition']['path'],'lake_id',[b])[0][ly,lx]
        held=((bits&0xbf)>0)|(lake>0)
        checks[f'range_{rid}_raw_protection']=bool(np.array_equal(held,actual['source_protect']))
        rr=np.array(ref[gy,gx]);zz=np.array(z[gy,gx]);low=np.asarray([comps[int(i)]['z13_min'] for i in base['range_stamp_label']],np.float32)
        seed_doc=read(cfg['inputs']['seed_reference']);vals,_=noise.sample([h,w],[b],seed_doc['noise'],'value',8)
        start=low+.12*(zz-low)+5.*vals[0][ly,lx];del vals
        start[held]=rr[held];floor=np.minimum(rr,.5);start=np.where(~held&(start<floor),floor,start).astype(np.float32)
        start_error=float(np.max(np.abs(start-actual['z_start'])))
        checks[f'range_{rid}_all_source_starts']=start_error==0 and np.array_equal(low,base['stamp_base_m'])
        lat,_=native.latlon(gy.astype(float),gx.astype(float));tp=1.-.15*np.clip((lat-55.)/(84.9-55.),0,1)-.15*np.clip((-lat-60.)/(75.-60.),0,1)
        cap=(np.float32(envelopes[str(rid)])*tp).astype(np.float32)
        checks[f'range_{rid}_all_tapered_ceilings']=bool(np.array_equal(cap,actual['ceiling']))
        with np.load(ROOT/raw[rid]['payload']['path'],allow_pickle=False) as f:expected_u=f['raw_u_shape']
        code=rec['family_code'];cv=api['CARVE'].get(code,api['CARVE'][1])
        fabric_doc=read(cfg['inputs']['fabric_reference']);vals,_=noise.sample([h,w],[b],fabric_doc['fabric_noise'],'unit',4)
        if code in (1,8,10,11):
            c=np.clip(coh[np.minimum(gy//96,coh.shape[0]-1),np.minimum(gx//96,coh.shape[1]-1)],0,1)
            expected_u*=1.+.12*np.clip(vals[0][ly,lx],-2,2)*(.5+.5*c)
        del vals
        expected_u=np.clip(expected_u,0,None);expected_u[held]=0
        u_error=float(np.max(np.abs(expected_u-actual['u_shape'])))
        checks[f'range_{rid}_all_fabric_uplift']=u_error==0
        expected_k=np.full(len(idx),cv[5],np.float32)
        if cv[2]>0:
            axis=float(atlas.get(rid,{}).get('axis_bearing_deg',0.));bearing={'across':axis+90.,'along':axis}.get(cv[4],axis)
            nz=independent_aniso((b[1]-b[0],b[3]-b[2]),bearing,api['NOISE_WL_KM']/px,cv[3] if cv[4]!='none' else 1.,noise.base.seeds.rng(api['SEED'],'lp','uplift_field_v2','carve',rid))
            expected_k*=(1.+cv[2]*np.clip(nz[ly,lx],-2,2)).astype(np.float32);del nz
        expected_k[held]=1;k_error=float(np.max(np.abs(expected_k-actual['k_mult'])))
        checks[f'range_{rid}_all_directional_erodibility']=k_error==0
        checks[f'range_{rid}_carving_family_fields']=bool((actual['family']==code).all() and
            np.array_equal(actual['acc_crit_km2'],np.where(held,0.,np.float32(cv[0]))) and
            np.array_equal(actual['d_mult'],np.where(held,1.,np.float32(cv[1]))))
        measurements.append(dict(range_id=rid,cells=len(idx),maximum_start_error_m=start_error,maximum_u_error=u_error,maximum_k_error=k_error))
        del actual,base,start,cap,expected_u,expected_k,low,rr,zz,idx,gy,gx,ly,lx
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_RANGE_PREFIX_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,measurements=measurements,
        scope='Every saved source-prefix cell replayed, including independently labelled whole class-4 bases and row-strip anisotropic noise. Seed/fabric reuse the separately verified global moments. This proves the prefix only; hole fill, current carry, driver and final carving remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_range_prefix_verified_') and profile.exists()
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.update(Path(m.__file__) for m in (noise.base.seeds,geometry))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
