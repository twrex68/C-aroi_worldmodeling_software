"""Publish georeferenced dry ground, channel bed and stage, an ArcGIS relief raster, and restart."""
import os
import tempfile
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import ColorInterp
from rasterio.transform import Affine
from rasterio.windows import Window

from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
CRS='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'
LABELS=('Terrain or bed elevation','Water surface')


def relief(ground,water,ns,east):
    centre=ground[1:-1,1:-1]
    valid=np.isfinite(centre)
    wet=np.isfinite(water[1:-1,1:-1])
    right,left=ground[1:-1,2:],ground[1:-1,:-2]
    below,above=ground[2:,1:-1],ground[:-2,1:-1]
    def difference(a,b,step):
        an=np.isfinite(a);bn=np.isfinite(b)
        n=an.astype(np.uint8)+bn.astype(np.uint8)
        return (np.where(an,a,centre)-np.where(bn,b,centre))/(step*np.maximum(n,1))
    dx=difference(right,left,east[:,None]);dy=difference(below,above,ns)
    # Light from the northwest and weaker northeast skylight give relief on both opposing walls.
    mag=np.sqrt(1.+dx*dx+dy*dy)
    light=.72*(.64+.48*dx+.60*dy)/mag+.28*(.79-.39*dx+.46*dy)/mag
    light=np.nan_to_num(np.clip(.49+.63*light,.32,1.15),nan=0.)
    slope=np.nan_to_num(np.hypot(dx,dy),nan=0.)
    exposed=np.minimum(slope/.63,1.)
    earth=np.array([168,168,136.])
    stone=np.array([202,190,159.])
    # The affine and illumination stay at true vertical scale. Short-range openness picks
    # out bedrock highs and loose talus without drawing contours or an artificial rim.
    from scipy.ndimage import gaussian_filter
    def broad_mean(sigma):
        mask=valid&~wet
        support=gaussian_filter(mask.astype(float),sigma,mode='nearest',truncate=2.5)
        total=gaussian_filter(np.where(mask,centre,0.),sigma,mode='nearest',truncate=2.5)
        return np.divide(total,support,out=np.nan_to_num(centre.copy()),where=support>.05)
    position=np.nan_to_num(.65*(centre-broad_mean(2.))+.35*(centre-broad_mean(5.)),nan=0.)
    exposure=np.tanh(position/8.)
    shade=np.clip(light+.14*exposure,.26,1.21)
    rgb=(earth+(stone-earth)*exposed[:,:,None])*shade[:,:,None]
    depth=np.maximum(0.,np.nan_to_num(water[1:-1,1:-1]-centre,nan=0.))
    mix=1.-np.exp(-depth/5.)
    rgb[wet]=(np.array([118.,186.,177.])+(np.array([29.,91.,119.])-np.array([118.,186.,177.]))*mix[wet,None])*(.93+.12*light[wet,None])
    rgba=np.zeros((4,*centre.shape),np.uint8)
    rgba[:3]=np.moveaxis(np.clip(rgb,0,255).astype(np.uint8),-1,0)
    rgba[3]=valid*255
    return rgba


def main(args):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY);store=Path(policy['destination'])
    build=max(HERE.glob('build_r*/out/BUILD.json'),key=lambda p:int(p.parents[1].name.split('_r')[1]))
    model=load_json(build);packed=build.parent/'CANYON.npz'
    assert model['status']=='PASS' and file_identity(packed)==model['packed']
    declared.require_inside('lp',model['native_bbox'],root=data)
    prefix='saral-carrand-central-canyon/'+model['packed']['sha256'][:12]
    with np.load(packed,allow_pickle=False) as f:
        z=f['elevation'];water=f['stage'];aff=Affine.from_gdal(*f['affine']);ns=float(f['ns']);ew=f['ew']
    h,w=z.shape
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        d=Path(tmp);tif=d/'terrain-and-stage-50m.tif';rgb=d/'shaded-canyon-50m.tif'
        base=dict(driver='GTiff',height=h,width=w,crs=CRS,transform=aff,tiled=True,
                  blockxsize=256,blockysize=256,compress='deflate',BIGTIFF='IF_SAFER')
        with rasterio.open(tif,'w',count=2,dtype='float64',nodata=np.nan,predictor=3,**base) as dst:
            dst.write(z,1);dst.write(water,2)
            for i,label in enumerate(LABELS,1):dst.set_band_description(i,label)
            dst.update_tags(vertical_datum='Cearoi mean sea level (m)',district='LP-E021',metres_per_sample='<=50',shoreline='signed Saral width and bed')
        with rasterio.open(tif) as src,rasterio.open(rgb,'w',count=4,dtype='uint8',photometric='RGB',predictor=2,**base) as dst:
            dst.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue,ColorInterp.alpha)
            for top in range(0,h,160):
                size=min(h-top,160)
                margin=15
                g,s=src.read(window=Window(-1,top-margin-1,w+2,size+2*margin+2),boundless=True,fill_value=np.nan)
                e=ew[np.clip(np.arange(top-margin,top+size+margin),0,h-1)]
                rgba=relief(g,s,ns,e)
                dst.write(rgba[:,margin:margin+size],window=Window(0,top,w,size))
            dst.update_tags(vertical_exaggeration=1.0)
        terrain='terrain/'+prefix+'/'+tif.name
        shade='terrain/'+prefix+'/'+rgb.name
        restart='restart/'+prefix+'/terrain-and-receivers.npz'
        control='drainage/'+prefix+'/reach.json'
        record=dict(terrain=terrain,shaded_relief=shade,restart=restart,control=control,blocks=model['blocks'],
             source=model['packed'],grade_source='restart/inland/south/grid.json',source_grid_identity=file_identity(store/'restart/inland/south/grid.json'),
             signed_inner_geometry='saral_bank_variation_approval_v2 and saral_width_amendment_approval_v1',
             coverage='Complete active water within the regional chart and those side slopes draining to it. The outer divide slopes require adjoining district outlets.',
             registry=model['registry'],build=file_identity(build),construction=file_identity(HERE/'build.py'),form=file_identity(HERE/'form.py'))
        meta=d/'reach.json';write(meta,dict(**record,construction_measurements=model))
        source={terrain:tif,shade:rgb,restart:packed,control:meta}
        files={p:(a,file_identity(a)) for p,a in source.items()}
        result=publish(store,'saral-carrand-central-canyon-'+model['packed']['sha256'][:12],files,record,policy,d)
        for path,(_,ident) in files.items():assert file_identity(store/path)==ident
        write(args.out/'PUBLISHED.json',dict(status='PASS',release=result['manifest'],**record))


if __name__=='__main__':dispatch(main)
