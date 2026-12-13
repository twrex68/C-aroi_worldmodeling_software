"""Package the same unannotated F3 comparison panels and both modeled shelf beds for ArcGIS Pro."""
import argparse,json,os,sys,shutil,traceback
from pathlib import Path
import numpy as np
import rasterio
from rasterio.enums import ColorInterp
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
HERE=Path(__file__).resolve().parent;EV=HERE.parent
sys.path.insert(0,str(EV/'fv30'))
from map import paint

def main(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    folder=data/'LP-review-data/ArcGIS/LP-F3-junction-review-v3';folder.mkdir(parents=True,exist_ok=True)
    build=load_json(EV/'fv30/build_r3/out/BUILD.json');viz=load_json(EV/'fv30/map_r3/out/MAP.json')
    assert file_identity(folder/'F3-junction-comparison.png')['sha256']==viz['sha256']
    manifest=load_json(store/build['release'])
    paths={};stats={}
    with np.load(store/build['paths'][2]) as f:marine,fresh=f['native_marine'],f['fresh']
    for name,src in zip(('Original fork','Revised fork'),build['paths'][:2]):
        assert file_identity(store/src)==manifest['files'][src]
        tif=folder/(name+' relief.tif')
        with rasterio.open(store/src) as ds:
            rgb=np.asarray(paint(ds.read(),marine,fresh)).transpose(2,0,1)
            profile=dict(driver='GTiff',crs=ds.crs,transform=ds.transform,width=ds.width,height=ds.height,
                         count=3,dtype='uint8',photometric='RGB',compress='deflate',tiled=True)
        if not tif.exists():
            with rasterio.open(tif,'w',**profile) as ds:
                ds.write(rgb);ds.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue)
        with rasterio.open(tif) as ds:assert np.array_equal(rgb,ds.read())
        paths[name]=str(tif)
    copies={'Fork elevation and stage':build['paths'][1],
            'Northern shelf':'terrain/fjords/r13-1/northern-shelf-blend-250m.tif',
            'Southeastern shelf':'terrain/fjords/r13-2/southeastern-trough-and-shelf-edge-250m.tif'}
    for lab,src in copies.items():
        target=folder/(lab+'.tif')
        if not target.exists():shutil.copyfile(store/src,target)
        assert file_identity(target)==file_identity(store/src)
        paths[lab]=str(target)
        with rasterio.open(target) as ds:
            counted=0;total=0.;squares=0.;low=np.inf;high=-np.inf
            for _,win in ds.block_windows(1):
                z=ds.read(1,window=win,masked=True).compressed().astype(float)
                if z.size:
                    counted+=len(z);total+=z.sum();squares+=z@z
                    low=min(low,float(z.min()));high=max(high,float(z.max()))
        mean=total/counted
        stats[lab]=dict(min=low,max=high,mean=mean,stddev=float(np.sqrt(max(0.,squares/counted-mean**2))),nsamples=counted)
    paths['Northern LP coast']=load_json(EV/'av30/arc_r2/out/ARCGIS.json')['overview']
    (out/'SOURCES.json').write_text(json.dumps(dict(status='PASS',folder=str(folder),layers=paths,statistics=stats),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
