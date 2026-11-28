"""Replay the reviewed fjord with its 8 km halo and replace the dry-wall incision only."""
import argparse,importlib.util,json,os,sys,traceback
from pathlib import Path
import numpy as np
import rasterio
from scipy import ndimage
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from relief import recut,ease,PITCH,drain_new_depressions

HERE=Path(__file__).resolve().parent
V4=HERE.parent/'fv31'
V4_EXPORT=V4/'export_r2/out/PUBLISHED.json'
PITCH_M=50.

def archive_builder():
    sys.path.insert(0,str(V4))
    spec=importlib.util.spec_from_file_location('reviewed_f3_v4_builder',V4/'build.py')
    builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
    return builder

def baseline(store):
    export=load_json(V4_EXPORT);manifest=store/export['manifest']
    assert file_identity(manifest)['sha256']==export['sha256']
    files=load_json(manifest)['files']
    terrain=Path(export['terrain'])
    key=terrain.relative_to(store).as_posix()
    restart,=[k for k in files if k.endswith('/source-and-restart.npz')]
    for path,name in ((terrain,key),(store/restart,restart)):
        assert file_identity(path)==files[name]
    return terrain,store/restart,export

def replay(root,old,store,aff,crs,baseline_data,source):
    shape=baseline_data.shape[1:];pad=old.PAD
    r,c=np.indices((shape[0]+2*pad,shape[1]+2*pad))
    x=aff.c+(c-pad+.5)*PITCH;y=aff.f-(r-pad+.5)*PITCH
    win=np.s_[pad:pad+shape[0],pad:pad+shape[1]]
    plan=load_json(old.PREV);features=plan['features']
    signed=load_json(store/plan['release'])['files']
    prior=plan['paths'][1]
    assert file_identity(store/prior)==signed[prior]
    with rasterio.open(store/prior) as ds:height=ds.read(1)
    paths={str(f['i']):source[str(f['i'])] for f in features}
    sea,upland,_=old.native_geography(root,crs,x,y)
    bank,target,weight,axis,spine=old.network_surface(x,y,paths,features)
    witness=np.zeros(x.shape,bool);margin=np.full(x.shape,-50000.)
    fixed=source['protected'];legacy=source['legacy_wet']
    for depth,radius in [(0.,260.),(8.,310.),(25.,500.),(55.,820.),(85.,1040.),(120.,1370.)]:
        witness[win]=(fixed&(height< -depth))|(legacy if depth==0 else False)
        if witness.any():
            setback=ndimage.distance_transform_edt(~witness)*PITCH
            margin=np.maximum(margin,radius-setback)
    bank=np.logaddexp(bank/160.,ndimage.gaussian_filter(margin,3.1)/160.)*160.
    witness.fill(False);witness[win]=fixed|legacy
    wet,z,area,plane=old.carve(x,y,bank,sea,target,weight,axis,spine,upland,witness)
    dry=~wet[win]
    np.testing.assert_array_equal(wet[win],source['candidate_wet'])
    np.testing.assert_array_equal(area[win].astype(np.int32),source['dry_contributing_area_cells'])
    np.testing.assert_array_equal(z[win][dry].astype(np.float32),baseline_data[0,dry])
    return wet,z,area,plane,win,x,y,upland

def run(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    terrain,source_path,export=baseline(store)
    with rasterio.open(terrain) as ds:
        data=ds.read();aff,crs,profile=ds.transform,ds.crs,ds.profile
        descriptions,units=ds.descriptions,ds.units
    old=archive_builder()
    with np.load(source_path) as src:
        wet,z,area,plane,win,x,y,upland=replay(root,old,store,aff,crs,data,src)
        from form import fabric
        delta,flow,details=recut(z,wet,plane,area,upland,fabric(x,y))
        rr,cc=np.indices(data.shape[1:])
        edge=np.minimum(np.minimum(rr,rr.max()-rr),np.minimum(cc,cc.max()-cc))
        taper=ease((edge-2.)/11.)
        adjustment=delta[win]*taper
        output=data.copy();land=~wet[win]
        output[0,land]=np.maximum(.001,data[0,land]+adjustment[land]).astype(np.float32)
        proposed=output[0].copy()
        output[0]=drain_new_depressions(proposed,data[0],~land,edge<=2)
        filled=output[0]-proposed
        np.testing.assert_array_equal(output[:,src['protected']],data[:,src['protected']])
        np.testing.assert_array_equal(output[:,~land],data[:,~land])
        np.testing.assert_array_equal(output[:,edge<=2],data[:,edge<=2])
        restart=out/'restart.npz'
        np.savez_compressed(restart,anchor_xy=src['anchor_xy'],protected=src['protected'],candidate_wet=~land,
            dry_contributing_area_cells=flow[win].astype('float32'),dry_delta_m=(output[0]-data[0]),
            edge_taper=taper.astype('float32'))
    candidate=out/'candidate.tif'
    with rasterio.open(candidate,'w',**profile) as ds:
        ds.write(output)
        for i,(description,unit) in enumerate(zip(descriptions,units),start=1):
            ds.set_band_description(i,description);ds.set_band_unit(i,unit)
    with rasterio.open(candidate) as ds:np.testing.assert_array_equal(ds.read(),output)
    dry_delta=output[0,land]-data[0,land]
    metrics={}
    for key in ('grade_change_m','bank_change_m','cut_detail_m','old_cut','new_cut'):
        metrics[key]=np.percentile(np.abs(details[key][win][land]),[50,90,99,100]).tolist()
    record=dict(status='PASS',review_only=True,active=False,registry_sha256=declared.record()['registry_sha256'],
        baseline=str(terrain),baseline_identity=file_identity(terrain),baseline_manifest=export['manifest'],
        baseline_restart=str(source_path),baseline_restart_identity=file_identity(source_path),
        candidate=str(candidate),candidate_path=str(candidate),candidate_identity=file_identity(candidate),
        restart=str(restart),restart_identity=file_identity(restart),pitch_m=PITCH_M,halo_m=old.PAD*PITCH_M,
        dry=int(land.sum()),wet=int((~land).sum()),replayed_dry_exact=int(land.sum()),
        repaired_hollow_cells=int(np.count_nonzero(filled)),maximum_hollow_repair_m=float(filled.max()),
        dry_change_p50_p90_p99_max_m=np.percentile(abs(dry_delta),[50,90,99,100]).tolist(),
        process_components_abs_p50_p90_p99_max=metrics,edge_collar_exact_cells=int((edge<=2).sum()),
        sources={p.name:file_identity(p) for p in (HERE/'relief.py',HERE/'build.py')})
    (out/'BUILD.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:run(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
