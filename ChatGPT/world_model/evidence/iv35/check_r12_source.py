"""Recover the true island shore routes, cap limits and the largest artificial valley-floor patches."""
import os
import sys
from pathlib import Path
import numpy as np
import rasterio
from scipy import ndimage
from PIL import Image
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
sys.path.insert(0,str(EV/'is35'))
from verify import examine

def diagnose(store,manifest,site):
    summary=manifest['summary']
    with rasterio.open(store/summary['raster']) as ds:
        z,sea=ds.read();aff=ds.transform;h,w=z.shape
    with np.load(store/summary['drainage']) as f:
        directions=f['directions'];rc=f['receiver']
    lat=aff.f+(np.arange(h)+.5)*aff.e
    hx=float(10512070.*np.deg2rad(aff.a)*np.cos(np.deg2rad(lat)).mean())
    hy=10512070.*np.deg2rad(-aff.e)
    flat=np.zeros(z.shape,bool)
    for nd,(dy,dx) in enumerate(directions,1):
        y,x=np.nonzero(rc==nd)
        a=z[y,x];diff=a-np.nan_to_num(z[y+dy,x+dx],nan=0.)
        flat[y,x]=(diff>0.)&(abs(diff-.00006*np.hypot(dy*hy,dx*hx))<=1.05*np.spacing(a)+2.e-6)
    labs,n=ndimage.label(flat,np.ones((3,3)))
    counts=np.bincount(labs.ravel(),minlength=2);counts[0]=0
    tag=int(np.argmax(counts));yy,xx=np.where(labs==tag)
    loc=list(map(int,(np.mean(yy),np.mean(xx)))) if yy.size else [h//2,w//2]
    return z,sea,(hy,hx),loc,dict(share_percent=100*flat.sum()/site['samples'],max_km2=float(counts[tag])*site['km2']/site['samples'])

def crop(z,pitch,loc,top):
    y,x=loc;h,w=z.shape;y=int(np.clip(y-155,0,max(0,h-310)));x=int(np.clip(x-185,0,max(0,w-370)))
    patch=z[y:y+310,x:x+370];p=np.nan_to_num(patch,nan=0.)
    dy,dx=np.gradient(p,*pitch)
    t=np.clip((.66-.51*dx+.55*dy)/np.sqrt(1+dx*dx+dy*dy),.1,1.)
    color=np.clip(p[...,None]/top,0.,1.)*np.array([59.,28.,41.])+np.array([142.,158.,113.])
    shade=np.uint8(np.clip(color*(.44+.86*t[...,None]),0.,255.));shade[~np.isfinite(patch)]=[208,218,220]
    return shade

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    batch=load_json(HERE/args.out.parent.name.replace('check_','build_')/'out/BUILT.json')
    sources={r['island']['gazetteer_id']:r for r in load_json(EV/'is35/survey_r2/out/SITES.json')['candidates']}
    rows=[]
    for item in batch['sites']:
        path=store/'releases'/item['manifest'];assert file_identity(path)==item['identity']
        site=item['island'];entry=examine(store,path,sources[site],root,args.out)
        new=load_json(path);old=load_json(store/'releases'/item['previous'])
        z0,s0,p0,c0,a=diagnose(store,old,entry)
        z1,s1,p1,_,b=diagnose(store,new,entry)
        np.testing.assert_array_equal(np.isfinite(z0),np.isfinite(z1))
        np.testing.assert_array_equal(s0,s1)
        assert p0==p1
        top=float(np.nanpercentile(z0,95));view=site+'-floor-before-after.png'
        Image.fromarray(np.concatenate([crop(z0,p0,c0,top),crop(z1,p1,c0,top)],axis=1)).save(args.out/view)
        entry.update(old_manifest=item['previous'],previous_flats=a,refined_flats=b,matched_native_view=view,
            before_after_m=np.percentile((z1-z0)[np.isfinite(z1)],[0,10,50,90,100]).tolist())
        rows.append(entry)
    write(args.out/'CHECK.json',dict(status='CHECKED',variant=batch['variant'],sites=rows,registry=declared.record()['registry_sha256']))
if __name__=='__main__':dispatch(main)
