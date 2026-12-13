"""Install the mutually aligned 22/53 surface, existing wet bank, runoff and restart geometry."""
import os,tempfile
from pathlib import Path
from xml.etree import ElementTree
import numpy as np
import rasterio
from rasterio.transform import Affine
from world_model.evidence.nr34.export import NAMES,SR,vrt
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
def areas(p,signed,terminal,valid,wet,h,w,lat,dy,dx):
    native_dry=np.full(len(p),h*w)
    native_dry[terminal]=np.count_nonzero(valid&~wet)
    upper=lat-(p[:,0]-.5)*h*dy
    lower=upper-h*dy
    full=10512.070**2*np.radians(dx*w)*(np.sin(np.radians(upper))-np.sin(np.radians(lower)))
    r=np.arange(h);a=np.radians(upper[terminal]-r*dy)
    per=10512.070**2*np.radians(dx)*(np.sin(a)-np.sin(a-np.radians(dy)))
    full[terminal]=float(np.sum(per[:,None]*(valid&~wet)))
    result={}
    for by,bx in np.unique(p//96,axis=0):
        block=((p//96)==[by,bx]).all(axis=1);name=f'{by}/{bx}'
        result[name]=dict(samples=int(native_dry[block].sum()),area_km2=float(full[block].sum()))
    return result,int(native_dry[signed].sum()),float(full[signed].sum())


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    proof=load_json(HERE/'route_r1/out/TERRAIN.json');pack=store/proof['restart'];assert file_identity(pack)==proof['restart_identity']
    source=HERE/'prepare_r1/out/GEOGRAPHY.npz';assert file_identity(source)==proof['geography']
    with np.load(pack) as f:
        p=f['coords'];signed=f['ruled'];z=f['height'];code=f['codes'];tid=int(f['terminal_index'])
        valid=f['terminal_valid'];wet=f['terminal_wet'];bed=f['terminal_bed'];h,w=map(int,f['subdivision']);lat,lon,dy,dx=map(float,[f['lat'],f['lon'],f['dy'],f['dx']])
    lo=p.min(axis=0);hi=p.max(axis=0)+1;declared.require_inside('lp',[*lo.tolist(),*hi.tolist()],root=root)
    div=np.array([h,w]);size=(hi-lo)*div
    aff=Affine(dx,0,lon+(lo[1]*w-w*.5)*dx,0,-dy,lat-(lo[0]*h-h*.5)*dy)
    blocks,nsigned,asigned=areas(p,signed,tid,valid,wet,h,w,lat,dy,dx)
    base='hill-country/22-53-to-fjord-'+proof['source_key']
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder);files={};tiles=[]
        def add(name,src):files[name]=(src,file_identity(src));return name
        z[tid,wet]=bed[wet]
        for group in np.unique(p//18,axis=0):
            which=np.flatnonzero(((p//18)==group).all(axis=1))
            top=p[which].min(axis=0);bottom=p[which].max(axis=0)+1
            shape=(bottom-top)*div;offset=(top-lo)*div;img=np.full((2,*shape),np.nan)
            for k in which:
                y,x=(p[k]-top)*div;img[0,y:y+h,x:x+w]=z[k]
                if k==tid:img[1,y:y+h,x:x+w]=np.where(wet,0.,np.nan)
            name=f'ground-{group[0]}-{group[1]}.tif';out=tmp/name
            with rasterio.open(out,'w',driver='GTiff',count=2,height=shape[0],width=shape[1],dtype='float64',transform=aff*Affine.translation(*offset[::-1]),
                 crs=SR,nodata=np.nan,tiled=True,blockxsize=128,blockysize=128,compress='deflate',predictor=3) as ds:
                ds.write(img);ds.update_tags(vertical_datum='Cearoi mean sea level',native_block='22/53')
                for j,label in enumerate(NAMES,1):ds.set_band_description(j,label);ds.set_band_unit(j,'m')
            add(f'terrain/{base}/{name}',out);tiles.append(dict(name=name,offset=offset.tolist(),shape=shape.tolist(),native_top=top.tolist(),native_bottom=bottom.tolist()))
        mosaic=tmp/'22-53-hills-to-the-northern-fjord-50m.vrt';vrt(mosaic,aff,size,tiles)
        tree=ElementTree.parse(mosaic);values=z[np.isfinite(z)]
        for band,vals in zip(tree.findall('VRTRasterBand'),(values,np.zeros(wet.sum()))):
            meta=ElementTree.SubElement(band,'Metadata')
            for key,v in dict(STATISTICS_MINIMUM=vals.min(),STATISTICS_MAXIMUM=vals.max(),STATISTICS_MEAN=vals.mean(),STATISTICS_STDDEV=vals.std(),STATISTICS_VALID_PERCENT=100.*len(vals)/(size[0]*size[1])).items():
                ElementTree.SubElement(meta,'MDI',key=key).text=str(float(v))
        tree.write(mosaic,encoding='utf-8',xml_declaration=True)
        view=add(f'terrain/{base}/{mosaic.name}',mosaic)
        flow=tmp/'receivers.npz';np.savez_compressed(flow,coords=p,codes=code,terminal_index=tid,terminal_wet=wet,
           moves=np.array([[0,0],[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]],np.int8))
        add(f'drainage/{base}/receivers.npz',flow)
        add(f'restart/{base}/geography.npz',source)
        summary=dict(vrt=view,restart=proof['restart'],restart_identity=proof['restart_identity'],curved_valley_controls=proof['controls'],ruled='22/53',
            dry=sum(v['samples'] for v in blocks.values()),dry_area_km2=sum(v['area_km2'] for v in blocks.values()),physical_blocks=blocks,
            signed_fine_samples=nsigned,signed_area_km2=asigned,existing_fjord_wet_fine=int(wet.sum()),new_shore_dry_fine=int((valid&~wet).sum()),
            zero_existing_wet_counted_as_new_land=True,tiles=len(tiles),registry=declared.record()['registry_sha256'])
        file=tmp/'tile-geometry.json';write(file,dict(**summary,tiles_info=tiles,native_box=[*lo.tolist(),*hi.tolist()],subdivision=[h,w],max_cell_m=proof['max_cell_m']))
        add(f'restart/{base}/tile-geometry.json',file)
        receipt=publish(store,'hill-country-22-53-fjord-charts-'+proof['source_key'],files,summary,policy,tmp)
        assert all(file_identity(store/name)==ident for name,(_,ident) in files.items())
    write(args.out/'PUBLISHED.json',dict(status='PASS',release=receipt,**summary))
if __name__=='__main__':dispatch(main)
