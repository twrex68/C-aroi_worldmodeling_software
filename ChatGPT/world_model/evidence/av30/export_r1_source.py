"""Build a compact, pyramided georeferenced ArcGIS overview and a full-resolution VRT with cached display statistics."""
import argparse
import json
import os
import tempfile
import traceback
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import rasterio
from rasterio.enums import ColorInterp,Resampling
from rasterio.transform import Affine
from rasterio.windows import Window
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
NO=-9999.
FACTOR=16
def tags(m):
    n,lo,hi,s,s2=m
    return dict(STATISTICS_MINIMUM=str(lo),STATISTICS_MAXIMUM=str(hi),STATISTICS_MEAN=str(s/n),
                STATISTICS_STDDEV=str(np.sqrt(max(0,s2/n-(s/n)**2))))
def add_stats(record,values):
    if values.size:
        v=values.astype(np.float64)
        record[0]+=v.size;record[1]=min(record[1],v.min());record[2]=max(record[2],v.max())
        record[3]+=v.sum();record[4]+=np.dot(v,v)
def main(work,out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')
    info=load_json(HERE.parent/'nc29/present_r5/out/GIS.json')
    source=Path(policy['destination'])/info['gis_mosaic']
    sig=file_identity(source)
    parent=data/'LP-review-data/ArcGIS'
    parent.mkdir(parents=True,exist_ok=True)
    final=parent/('Fjords-'+sig['sha256'][:12])
    work.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=parent,prefix='.fjords-') as temp:
        stage=Path(temp)
        elev=stage/'Northern-fjords-overview-elevation.tif'
        preview=stage/'Northern-fjords-overview.tif'
        vrt=stage/'Northern-fjords-50m.vrt'
        ranges=[[0,np.inf,-np.inf,0.,0.] for _ in range(5)]
        with rasterio.Env(GDAL_CACHEMAX=150_000_000, GDAL_PAM_ENABLED='NO'),rasterio.open(source) as src:
            assert src.width%FACTOR==src.height%FACTOR==0
            h,w=src.height//FACTOR,src.width//FACTOR
            common=dict(driver='GTiff',height=h,width=w,transform=src.transform*Affine.scale(FACTOR),
                        crs=src.crs,tiled=True,blockxsize=256,blockysize=256,compress='deflate',SPARSE_OK='TRUE')
            with rasterio.open(elev,'w',**common,count=2,dtype='float32',nodata=NO,predictor=3) as dst, rasterio.open(
                    preview,'w',**common,count=3,dtype='uint8',photometric='RGB',nodata=0) as rgb:
                rgb.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue)
                for y in range(0,h,256):
                    for x in range(0,w,256):
                        dy,dx=min(256,h-y),min(256,w-x)
                        small=Window(x,y,dx,dy)
                        value=src.read(window=Window(x*FACTOR,y*FACTOR,dx*FACTOR,dy*FACTOR),
                                       out_shape=(2,dy,dx),resampling=Resampling.nearest)
                        land=value[0]!=NO;water=(value[1]!=NO)&land
                        if not land.any():continue
                        dst.write(value,window=small)
                        for k in range(2):add_stats(ranges[k],value[k][value[k]!=NO])
                        image=np.zeros((3,dy,dx),np.uint8)
                        dep=np.maximum(value[1][water]-value[0][water],0)
                        t=np.clip(dep/200.,0,1)
                        for k,(shallow,deep,ground) in enumerate([(157,19,192),(224,74,152),(211,135,85)]):
                            image[k][water]=np.rint(shallow+(deep-shallow)*t).astype('uint8')
                            image[k][land&~water]=ground
                            add_stats(ranges[k+2],image[k][land])
                        rgb.write(image,window=small)
                for handle,stats in ((dst,ranges[:2]),(rgb,ranges[2:])):
                    handle.build_overviews([2,4,8,16,32],Resampling.nearest)
                    for k,r in enumerate(stats,1):handle.update_tags(k,**tags(r))
                    handle.update_tags(source_vrt_sha256=sig['sha256'],overview_sample='Nearest source centre at 800 m; use full resolution for individual branches.')
                for k,title in enumerate(('Terrain or bed elevation (m)','Water surface (m)'),1):dst.set_band_description(k,title)
            tree=ET.parse(source)
            for band in tree.getroot().findall('VRTRasterBand'):
                k=int(band.attrib['band'])
                for it in band.iter('SourceFilename'):
                    if it.get('relativeToVRT')=='1':
                        it.text=(source.parent/it.text).resolve().as_posix()
                        it.set('relativeToVRT','0')
                md=band.find('Metadata')
                if md is None:md=ET.SubElement(band,'Metadata')
                for name,value in dict(**tags(ranges[k-1]),STATISTICS_APPROXIMATE='YES').items():
                    ET.SubElement(md,'MDI',key=name).text=value
                overview=ET.SubElement(band,'Overview')
                ET.SubElement(overview,'SourceFilename',relativeToVRT='1').text=elev.name
                ET.SubElement(overview,'SourceBand').text=str(k)
            tree.write(vrt,encoding='utf-8',xml_declaration=True)
        with rasterio.open(vrt) as r,rasterio.open(elev) as e,rasterio.open(preview) as p:
            assert FACTOR in r.overviews(1) and len(e.overviews(1))>=5 and p.colorinterp[:3]==(ColorInterp.red,ColorInterp.green,ColorInterp.blue)
            assert 'STATISTICS_MEAN' in r.tags(1) and 'STATISTICS_MEAN' in p.tags(1)
            np.testing.assert_array_equal(r.read(out_shape=(2,32,64)),e.read(out_shape=(2,32,64)))
        products={p.name:file_identity(p) for p in (vrt,elev,preview)}
        if final.is_dir():
            assert all(file_identity(final/k)==v for k,v in products.items())
        else:
            final.mkdir()
            for f in (elev,preview,vrt):os.replace(f,final/f.name)
        (out/'VIEW.json').write_text(json.dumps(dict(folder=str(final),sources=info['gis_mosaic'],source=sig,
                    statistics_sample_counts=[int(q[0]) for q in ranges[:2]],overview_shape=[h,w],products=products,
                    source_pixel_size_m=50,overview_pixel_size_m=800,terrain_vrt=str(final/vrt.name),
                    rgb_overview=str(final/preview.name)),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
