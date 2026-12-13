"""Generate part of the continuous hills and adjoining valleys against their actual fjord receiver."""
import hashlib,os,tempfile
from pathlib import Path
import numpy as np
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from landform import fine_fields

HERE=Path(__file__).resolve().parent
N=5
def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    report=HERE/'prepare_r1/out/GEOGRAPHY.json';geom=load_json(report);source=report.with_name('GEOGRAPHY.npz')
    assert file_identity(source)==geom['geography']
    with np.load(source) as f:
        box=f['bbox'];dry=f['dry'];sea=f['marine'];signed=f['signed'];hill=f['hill_share'];rough=f['rough_share']
        ice=f['ice_share'];bg=f['background'];coast=f['coast_km'];step=f['step_km'];h,w=map(int,f['subdivision'])
    declared.require_inside('lp',box.tolist(),root=root)
    p=np.argwhere(dry|sea)+box[:2];marine=sea[tuple((p-box[:2]).T)]
    key=hashlib.sha256((geom['geography']['sha256']+file_identity(HERE/'landform.py')['sha256']).encode()).hexdigest()[:12]
    complete=sorted(HERE.glob('carve_r*/out/CARVED.json'))
    done={load_json(s)['index'] for s in complete if load_json(s)['source_key']==key}
    index=next(i for i in range(N) if i not in done)
    first,last=np.linspace(0,len(p),N+1).astype(int)[index:index+2];ids=np.arange(first,last,dtype=int)
    z,floor,summary,net=fine_fields(p,marine,hill,rough,ice,bg,coast,step,box,h,w,ids)
    assert np.isfinite(z).all() and np.isfinite(floor).all()
    assert z[~marine[ids]].min()>0. and (z>=floor).all()
    label=f'hill-country-22-53-northern-restart-{key}-part-{index+1}'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder);loc=tmp/'part.npz';np.savez_compressed(loc,index=ids,coords=p[ids],height=z)
        relative=f'restart/hill-country/22-53-{key}/pregrade-{index+1}.npz'
        files={relative:(loc,file_identity(loc))}
        if index==0:
            lines=tmp/'streams.npz'
            np.savez_compressed(lines,start_yx_km=net[0],end_yx_km=net[1],start_bed_m=net[2],end_bed_m=net[3],
                 start_area_age_development_width_depth=net[4],end_area_age_development_width_depth=net[5])
            name=f'drainage/hill-country/22-53-{key}/curved-valley-controls.npz'
            files[name]=(lines,file_identity(lines))
        release=publish(store,label,files,dict(source=file_identity(source),class_proof=summary,part=index+1,total=N),policy,tmp)
        for name,(_,ident) in files.items():assert file_identity(store/name)==ident
    write(args.out/'CARVED.json',dict(status='PASS',source_key=key,index=index,first=int(first),last=int(last),total=N,release=release,
        restart=relative,restart_identity=file_identity(store/relative),unsigned_pregrade_height_range_m=[float(z.min()),float(z.max())],
        class_proof=summary,registry=declared.record()['registry_sha256']))
if __name__=='__main__':dispatch(main)
