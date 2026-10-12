"""Read-only diagnosis of exact rejected receiving-profile support."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
import carrand_receiving_raster_v1 as raster
PROFILE=PKG/'profiles/carrand_receiving_seal_verify_v2.json'


def worker(report):
    cfg=load_json(PROFILE)
    for r in cfg['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    seal=read(cfg['inputs']['seal']);survey=read(cfg['inputs']['survey']);a=arrays(survey['payload'])
    control=load_json(ROOT/seal['control_json']['path']);features={r['id']:r for r in control['features']}
    with np.load(ROOT/seal['control_npz']['path']) as f:d={k:f[k] for k in f.files}
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    geom=SGEO.sheet_geom('lp',7572,8192);rows=[]
    for i,row in enumerate(survey['links']):
        if not row['release_cells']:continue
        key=f'link_{i:03d}_';b=row['bbox'];cls=a[key+'cls'];bits=a[key+'raw_protect'];mask=a[key+'release']
        water=a[key+'original_water'];prot=((bits&0xbf)>0)|np.isin(cls,[0,1,2,3])|water
        f=features[row['id']];p=row['id']+'__';cf=d[p+'centre_frac'];st=f['stations']
        sm=dict(y=d[p+'centre_y'],x=d[p+'centre_x'],radius=.5*np.interp(cf,[s['frac'] for s in st],[s['width_km'] for s in st]),depth=np.interp(cf,[s['frac'] for s in st],[s['depth_m'] for s in st]))
        stamp=raster.stamp(sm,b);g=geom.geom_grid(np.arange(b[0],b[1],dtype=float),np.arange(b[2],b[3],dtype=float));gy=np.hypot(g['gyy'],g['gxy']);gx=np.hypot(g['gyx'],g['gxx']);yy,xx=np.indices(cls.shape)
        probes={}
        for name,seeds in [('full_unprotected',stamp['trunk']),('full_eligible',stamp['trunk']&(~prot|mask)&(cls!=5)),('appended_unprotected',a[key+'child_trunk'])]:
            _,(ny,nx)=ndimage.distance_transform_edt(~seeds,sampling=(float(np.median(gy)),float(np.median(gx))),return_indices=True)
            distance=np.hypot((yy-ny)*gy,(xx-nx)*gx);radius=(stamp['radius'] if name!='appended_unprotected' else a[key+'child_radius_km'])[ny,nx]
            covered=(distance<radius)|seeds
            bad=[]
            for y,x in np.argwhere(mask&~covered):
                py,px=int(ny[y,x]),int(nx[y,x]);bad.append(dict(native_yx=[int(y+b[0]),int(x+b[2])],donor_native_yx=[py+b[0],px+b[2]],distance_km=float(distance[y,x]),radius_km=float(radius[y,x]),donor_cls=int(cls[py,px]),donor_bits=int(bits[py,px])))
            probes[name]=dict(uncovered=len(bad),cells=bad)
        rows.append(dict(id=row['id'],probes=probes,whole_feature_bounds=[float(sm['y'].min()),float(sm['y'].max()),float(sm['x'].min()),float(sm['x'].max())],trunk_protected_outside_release=int((stamp['trunk']&prot&~mask).sum())))
    write_new_json(report,dict(passed=True,inputs=cfg['inputs'],findings=rows,scope='Read-only diagnosis; no geometry, release mask or source field changed.'))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(raster.__file__),Path(__file__).with_name('adopt_saral_feature_cuts_v2.py'))))
