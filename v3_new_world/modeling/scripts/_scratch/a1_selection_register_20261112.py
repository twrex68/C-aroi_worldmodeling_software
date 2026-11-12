"""Register accepted frames in the GIS environment for the isolated solver.
Reuse the exact-grid grouping from a1_binding_capacity. No resampling,
replacement of accepted cells or cross-environment binary package imports.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
import numpy as np
from pyproj import CRS
import rasterio
try:import cearoi_erosion_v7
except ModuleNotFoundError as exc:diagnosis=dict(error=repr(exc),module=exc.name,interpreter=sys.executable)
else:raise AssertionError('Expected missing GIS routing dependency not reproduced')
(O/'IMPORT_DIAGNOSIS.json').write_text(json.dumps(diagnosis,indent=2)+'\n',encoding='utf-8')
apath=B/'a1_selection_confirmation_20261112/out/APPROVAL.json';approval=read(apath);groups=[];rows=[]
for f in approval['registered_frames']:
    crs=CRS(f['crs_wkt']);phase=[round(f['transform'][k]%25,6) for k in (2,5)]
    g=next((g for g in groups if g['source_id']==f['source_id'] and g['phase']==phase and CRS(g['crs_wkt']).equals(crs)),None)
    if g is None:g=dict(source_id=f['source_id'],phase=phase,crs_wkt=f['crs_wkt'],frames=[]);groups.append(g)
    g['frames'].append(f)
for gi,g in enumerate(groups):
    frames=g['frames'];left=min(f['transform'][2] for f in frames);top=max(f['transform'][5] for f in frames);right=max(f['transform'][2]+f['shape'][1]*25 for f in frames);bottom=min(f['transform'][5]-f['shape'][0]*25 for f in frames);shape=(round((top-bottom)/25),round((right-left)/25));assert np.prod(shape)<13000000
    z=np.full(shape,np.nan,np.float32);valid=np.zeros(shape,bool);eligible=np.zeros(shape,bool);custody=np.full(shape,-1,np.int16);offsets=[]
    for fi,f in enumerate(frames):
        assert sha(R/f['grid_path'])==f['grid_sha256'] and sha(R/f['mask_path'])==f['mask_sha256']
        with np.load(R/f['mask_path']) as a:m=a[f['mask_key']]
        if f['height_key']:
            with np.load(R/f['grid_path']) as a:zz=a[f['height_key']];vv=np.isfinite(zz)
        else:
            with rasterio.open(R/f['grid_path']) as ds:zz=ds.read(1);vv=(ds.read_masks(1)>0)&np.isfinite(zz)
        assert m.shape==zz.shape and vv[m].all() and int(m.sum())/1600==f['area_km2']
        yy=(top-f['transform'][5])/25;xx=(f['transform'][2]-left)/25;assert yy==int(yy) and xx==int(xx);y,x=int(yy),int(xx);sl=np.s_[y:y+zz.shape[0],x:x+zz.shape[1]]
        assert not (eligible[sl]&m).any();take=vv&~valid[sl];z[sl][take]=zz[take];valid[sl]|=vv;z[sl][m]=zz[m];eligible[sl]|=m;custody[sl][m]=fi;assert np.array_equal(z[sl][m],zz[m]);offsets.append(dict(frame=f,offset_yx=[y,x]))
    p=O/f'group_{gi:02d}.npz';np.savez_compressed(p,height_m=z,valid=valid,eligible=eligible,custody=custody)
    rows.append(dict(source_id=g['source_id'],group_index=gi,crs_wkt=g['crs_wkt'],shape=list(shape),transform=[25,0,left,0,-25,top],frames=offsets,payload=str(p.relative_to(R)),sha256=sha(p),admitted_km2=int(eligible.sum())/1600))
result=dict(status='REGISTERED_ACCEPTED_HEIGHTS_UNCHANGED',approval_sha256=sha(apath),groups=rows,distinct_sources=len({r['source_id'] for r in rows}),admitted_km2=sum(r['admitted_km2'] for r in rows),layouts=0,terrain_attempts=0,limitations='Common CRS and pixel phase only; disjoint accepted masks retain exact own-frame heights. Unaccepted background uses first valid original data for diagnostic routing; it is not admitted.')
assert abs(result['admitted_km2']-8133.145625)<1e-9
(O/'MANIFEST.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(groups=len(rows),sources=result['distinct_sources'],admitted=result['admitted_km2'])))
