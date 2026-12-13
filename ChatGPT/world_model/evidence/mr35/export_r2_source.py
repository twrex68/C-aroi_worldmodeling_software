"""Install a portable GIS water/terrain mosaic plus the actual fine drainage and absolute grade."""
import os
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import Affine
from world_model.obligations import declared
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
DEST='southern-lake-drawn-river/ink-10-v2'
BATCH='southern-great-lake-marked-outlet-terrain-v2'
SR='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'
MOVES=np.array([(0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)])
NAMES=('Terrain or bed elevation','Water surface')


def codes(values,locks,coord,dy,dx):
    n,h,w=values.shape
    table={tuple(p):i for i,p in enumerate(coord)}
    y,x=np.indices((h,w))
    out=np.zeros(values.shape,np.uint8)
    ends=np.arange(values.size,dtype=np.int32).reshape(values.shape)
    for k,p in enumerate(coord):
        active=np.isfinite(values[k])&~locks[k]
        if not active.any():continue
        adj=np.array([[table.get((p[0]+i,p[1]+j),-1) for j in (-1,0,1)] for i in (-1,0,1)])
        def extract(y,x):
            z=adj[y//h+1,x//w+1];return z,np.where(z>=0,values[z,y%h,x%w],np.nan)
        best=np.zeros((h,w))
        for m,(u,v) in enumerate(MOVES[1:],1):
            dest,other=extract(y+u,x+v)
            fall=(values[k]-other)/np.hypot(u*dy,v*dx[k])
            valid=active&(fall>best)
            if u and v:
                valid &= np.isfinite(extract(y+u,x)[1])&np.isfinite(extract(y,x+v)[1])
            best[valid]=fall[valid];out[k,valid]=m
            ids=(dest*h+(y+u)%h)*w+(x+v)%w
            ends[k,valid]=ids[valid]
        assert (out[k,active]>0).all(),(p,int((active&(out[k]==0)).sum()))
    links=ends.ravel()
    for _ in range(30):
        nxt=links[links]
        if np.array_equal(nxt,links):break
        links=nxt
    assert locks.ravel()[links[np.isfinite(values).ravel()]].all()
    return out


def vrt(path,affine,shape,tiles):
    doc=ET.Element('VRTDataset',rasterXSize=str(shape[1]),rasterYSize=str(shape[0]))
    ET.SubElement(doc,'SRS').text=SR;ET.SubElement(doc,'GeoTransform').text=','.join(str(v) for v in affine.to_gdal())
    md=ET.SubElement(doc,'Metadata');ET.SubElement(md,'MDI',key='vertical_datum').text='Cearoi mean sea level'
    for idx,name in enumerate(NAMES,1):
        b=ET.SubElement(doc,'VRTRasterBand',dataType='Float64',band=str(idx))
        ET.SubElement(b,'Description').text=name;ET.SubElement(b,'NoDataValue').text='nan';ET.SubElement(b,'UnitType').text='m'
        for item in tiles:
            y,x=item['offset'];h,w=item['shape'];a=ET.SubElement(b,'SimpleSource')
            ET.SubElement(a,'SourceFilename',relativeToVRT='1').text=item['name'];ET.SubElement(a,'SourceBand').text=str(idx)
            for key,xx,yy in (('SrcRect',0,0),('DstRect',x,y)):
                ET.SubElement(a,key,xOff=str(xx),yOff=str(yy),xSize=str(w),ySize=str(h))
    ET.ElementTree(doc).write(path,encoding='utf-8',xml_declaration=True)


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);store=Path(policy['destination'])
    build=sorted(HERE.glob('build_r*/out/BUILD.json'))[-1];meta=load_json(build);packet=build.parent/'TERRAIN.npz'
    if not packet.exists():packet=store/f'restart/{DEST}/terrain.npz'
    assert file_identity(packet)==meta['file']
    with np.load(packet) as f:
        p=f['coords'];z=f['ground_or_bed_m'];w=f['stage_m'];insea=f['sea_wet'];lakewet=f['lake_wet'];div=f['subdivisions'];lat,lon,dlat,dlon=f['transform']
    sy,sx=div;dy=-dlat/sy;dx=dlon/sx;lo=p.min(axis=0);hi=p.max(axis=0)+1
    geo=Affine(dx,0,lon+(lo[1]*sx-sx/2)*dx,0,-dy,lat-(lo[0]*sy-sy/2)*dy)
    ew=10512070*np.cos(np.radians(lat+p[:,0]*dlat))*np.radians(dx);ns=10512070*np.radians(dy)
    assert max(ew.max(),ns)<=50.
    wet=np.isfinite(w);dry=np.isfinite(z)&~wet
    water=np.where(lakewet,np.nan,w)
    wc=codes(water,insea,p,ns,ew);bc=codes(np.where(wet,w,z),wet,p,ns,ew)
    fine_lat=lat+p[:,0,None]*dlat-(np.arange(sy)[None,:]-sy//2)*dy
    area=10512.070**2*np.radians(dx)*(np.sin(np.radians(fine_lat+dy/2))-np.sin(np.radians(fine_lat-dy/2)))
    def frame(mask,q):
        sub=mask[q]
        return dict(samples=int(sub.sum()),area_km2=float(np.sum(sub.sum(axis=2)*area[q])))
    per={}
    for key in np.unique(p//96,axis=0):
        q=((p//96)==key).all(axis=1);per['/'.join(map(str,key))]=dict(wet=frame(wet,q),dry=frame(dry,q))
    q=np.ones(len(p),bool);tot={k:frame(mask,q) for k,mask in (('wet',wet),('dry',dry),('open_river',wet&~insea&~lakewet),
              ('lake',lakewet),('sea',insea))}
    with tempfile.TemporaryDirectory(dir=args.work) as temp:
        work=Path(temp);items=[];files={}
        for g in np.unique(p//32,axis=0):
            ids=np.flatnonzero(((p//32)==g).all(axis=1));a=p[ids].min(axis=0);b=p[ids].max(axis=0)+1
            shape=(b-a)*div;img=np.full((2,*shape),np.nan)
            for k in ids:
                yy,xx=(p[k]-a)*div
                img[0,yy:yy+sy,xx:xx+sx]=z[k];img[1,yy:yy+sy,xx:xx+sx]=w[k]
            off=(a-lo)*div;tf=geo*Affine.translation(int(off[1]),int(off[0]))
            name=f'river-{g[0]}-{g[1]}.tif';tile=work/name
            with rasterio.open(tile,'w',driver='GTiff',dtype='float64',count=2,width=int(shape[1]),height=int(shape[0]),tiled=True,
                    blockxsize=128,blockysize=128,compress='deflate',predictor=3,transform=tf,crs=SR,nodata=np.nan) as ds:
                ds.write(img);ds.update_tags(vertical_datum='Cearoi mean sea level')
                for i,n in enumerate(NAMES,1):ds.set_band_description(i,n);ds.set_band_unit(i,'m')
            items.append(dict(name=name,offset=off.tolist(),shape=shape.tolist()))
            files[f'terrain/{DEST}/{name}']=(tile,file_identity(tile))
        dest=f'terrain/{DEST}/river-and-banks.vrt';v=work/'river-and-banks.vrt';vrt(v,geo,(hi-lo)*div,items);files[dest]=(v,file_identity(v))
        with rasterio.open(v) as ds:
            assert ds.descriptions==NAMES
        dirs=work/'receivers.npz';np.savez_compressed(dirs,coords=p,channel_to_sea=wc,bank_to_water=bc,moves=MOVES)
        summary=dict(vrt=dest,tiles=len(items),native_bounds=[*lo.tolist(),*hi.tolist()],areas=tot,physical_blocks=per,
                    true_lake_stage_m=meta['exact_lake_stage'],true_sea_stage_m=0.,pitch_yx_m=[float(ns),[float(ew.min()),float(ew.max())]])
        details=work/'geometry.json';write(details,dict(**summary,tiles_info=items))
        fitted=sorted(HERE.glob('reach_r*/out/COURSE.npz'))[-1]
        files.update({f'drainage/{DEST}/receivers.npz':(dirs,file_identity(dirs)),f'drainage/{DEST}/fitted-grade.npz':(fitted,file_identity(fitted)),
                f'restart/{DEST}/terrain.npz':(packet,file_identity(packet)),f'restart/{DEST}/geometry.json':(details,file_identity(details))})
        for rel,local in [(f'drainage/{DEST}/ring-datum.json',HERE/'datum_r1/out/DATUM.json'),(f'drainage/{DEST}/shore-ring.npz',HERE/'datum_r1/out/REGION.npz')]:
            files[rel]=(local,file_identity(local))
        release=publish(store,BATCH,files,summary,policy,work)
    write(args.out/'PUBLISHED.json',dict(status='PASS',release=release,**summary))


if __name__=='__main__':dispatch(main)
