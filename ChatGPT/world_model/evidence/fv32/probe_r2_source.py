"""Trace v4 short wall marks to the terms that generated them on common measured land."""
import argparse,json,os,sys,traceback
from pathlib import Path
import numpy as np
import rasterio
from scipy import ndimage as nd
from world_model.obligations import declared
from world_model.safe_io import load_json
from build import HERE,baseline,archive_builder,replay
from relief import incision,ease,land_mean
from check import directional_texture,WINDOWS

def run(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    terrain,source,_=baseline(store)
    with rasterio.open(terrain) as ds:data=ds.read();aff,crs=ds.transform,ds.crs
    old=archive_builder()
    with np.load(source) as src:wet,z,area,plane,win=replay(root,old,store,aff,crs,data,src)
    y,x=np.indices(wet.shape,dtype=float)
    x=aff.c+(x-old.PAD+.5)*50.;y=aff.f-(y-old.PAD+.5)*50.
    form=sys.modules['form']
    _,upland,_=old.native_geography(root,crs,x,y)
    belt,ribs,slabs,edges=form.fabric(x,y)
    raw=(nd.distance_transform_edt(~wet)-nd.distance_transform_edt(wet))*50.
    inland=np.maximum(0.,.75*nd.gaussian_filter(raw,3.,mode='nearest')+.25*raw)
    shore=form.shore_factor(plane,wet,inland)
    full=np.clip(.255+.15*belt+.093*ribs+.040*slabs,.13,.54)
    local=ease(inland/850.)*(139*belt+53*ribs+25*slabs+9*edges)
    def pre(grade,relief):
        wall=upland*(1.-np.exp(-inland*grade/upland))
        return wall*(1.+.8*np.tanh(relief/np.maximum(30.,.8*wall)))
    conceptual=pre(full,local)
    shaved=incision(area)*ease(inland/300.)
    np.testing.assert_allclose(z[~wet],(np.maximum(.035,conceptual-shaved)*shore)[~wet],rtol=0,atol=1e-8)
    def change(a):
        return np.where(wet,z,z+shore*a)[win]
    candidates={'v4':z[win], 'old cuts filled':change(shaved),'remove sub-200m grade variation':change(pre(nd.gaussian_filter(full,4.),local)-conceptual),
        'remove sub-350m grade variation':change(pre(nd.gaussian_filter(full,7.),local)-conceptual),
        'remove sub-200m separately added roughness':change(pre(full,nd.gaussian_filter(local,4.))-conceptual),
        'smooth height below 150m':change(nd.gaussian_filter(conceptual,3.)-conceptual)}
    metrics={}
    dry=~wet[win]
    for name,heights in candidates.items():
        response=directional_texture(heights)['fine'][0]
        mask=nd.distance_transform_edt(np.pad(dry,1))[1:-1,1:-1]>22.
        r0,r1,c0,c1=WINDOWS['southwest wall']
        chosen=np.zeros_like(mask);chosen[r0:r1,c0:c1]=True;mask&=chosen
        if name=='v4':strong=response[mask]>=np.percentile(response[mask],90.)
        metrics[name]=dict(fixed_v4_sites=float(response[mask][strong].mean()),
            full_p90=float(np.percentile(response[mask],90.)),height_delta_p90_m=float(np.percentile(abs(heights[mask]-z[win][mask]),90)))
    (out/'TRACE.json').write_text(json.dumps(dict(status='PASS',window='southwest wall',measure=metrics),indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:run(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
