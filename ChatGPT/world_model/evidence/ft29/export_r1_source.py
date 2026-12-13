"""Write the sparse five-plate raster as ordinary georeferenced elevation and water-surface bands."""
import argparse
import hashlib
import json
import os
import time
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from rasterio.windows import Window
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import load_json,file_identity
HERE=Path(__file__).resolve().parent
POLICY=HERE.parent/'rg28/EXTERNAL_RETENTION.json'
S=4096
B=512
NO=-9999.
def field(z,n):return np.load(BytesIO(z.read(n+'.npy')),allow_pickle=False)
def convert(src,dst,region):
    ry,rx=region;aff=Affine(50,0,rx*S*50,0,-50,-ry*S*50)
    crs=CRS.from_proj4('+proj=lcc +lat_0=70 +lat_1=70 +lon_0=68 +R=10512070 +units=m +no_defs')
    count=0
    with ZipFile(src) as z:
        blocks=field(z,'blocks');slots=field(z,'stage_slots');stages=field(z,'stage_m')
        with rasterio.open(dst,'w',driver='GTiff',width=S,height=S,count=2,dtype='float32',transform=aff,crs=crs,nodata=NO,tiled=True,blockxsize=B,blockysize=B,compress='deflate',zlevel=3,predictor=3,SPARSE_OK='TRUE') as tif:
            tif.set_band_description(1,'Fjord bed elevation (m)');tif.set_band_description(2,'Fjord water surface (m)')
            for y,x in blocks:
                tag=f'{y}_{x}/';role=field(z,tag+'role');wet=role==1
                if not wet.any():continue
                f=field(z,tag+'feature');zz=field(z,tag+'bed_m');s=stages[np.searchsorted(slots,f)].astype(np.float32)
                values=np.full((2,B,B),NO,np.float32);values[0,wet]=zz;values[1,wet]=s
                tif.write(values,window=Window(int(x)*B,int(y)*B,B,B));count+=len(f)
        with rasterio.open(dst) as tif:
            assert tif.transform==aff and tif.crs==crs and tif.nodata==NO
            saved={tuple(map(int,v)) for v in blocks}
            for y in range(8):
                for x in range(8):
                    pixels=tif.read(window=Window(x*B,y*B,B,B))
                    if (y,x) not in saved:
                        assert np.all(pixels==NO);continue
                    tag=f'{y}_{x}/';wet=field(z,tag+'role')==1;f=field(z,tag+'feature')
                    assert np.all(pixels[:,~wet]==NO)
                    assert np.array_equal(pixels[0,wet],field(z,tag+'bed_m'))
                    assert np.array_equal(pixels[1,wet],stages[np.searchsorted(slots,f)].astype(np.float32))
    return count

def mosaic(work,root,policy,key,tiles):
    entries=[v for v in tiles.values() if v['samples']];y=[v['region'][0] for v in entries];x=[v['region'][1] for v in entries]
    y0,x0=min(y),min(x);w=(max(x)-x0+1)*S;h=(max(y)-y0+1)*S
    doc=ET.Element('VRTDataset',rasterXSize=str(w),rasterYSize=str(h))
    with rasterio.open(root/entries[0]['file']) as src:ET.SubElement(doc,'SRS').text=src.crs.to_wkt()
    ET.SubElement(doc,'GeoTransform').text=f'{x0*S*50},50,0,{-y0*S*50},0,-50'
    for band,label in [(1,'Fjord bed elevation (m)'),(2,'Fjord water surface (m)')]:
        b=ET.SubElement(doc,'VRTRasterBand',dataType='Float32',band=str(band));ET.SubElement(b,'Description').text=label;ET.SubElement(b,'NoDataValue').text=str(NO)
        for v in sorted(entries,key=lambda a:a['region']):
            ry,rx=v['region'];s=ET.SubElement(b,'SimpleSource')
            ET.SubElement(s,'SourceFilename',relativeToVRT='1').text='geotiff/'+Path(v['file']).name
            ET.SubElement(s,'SourceBand').text=str(band)
            ET.SubElement(s,'SrcRect',xOff='0',yOff='0',xSize=str(S),ySize=str(S))
            ET.SubElement(s,'DstRect',xOff=str((rx-x0)*S),yOff=str((ry-y0)*S),xSize=str(S),ySize=str(S))
    ET.indent(doc);path=work/'Fjords-50m.vrt';ET.ElementTree(doc).write(path,encoding='utf-8',xml_declaration=True)
    dest=f'terrain/fjords/s13/atlas-{key}/Fjords-50m.vrt';summary=dict(gis_mosaic=dest,regions=len(tiles),physical_regions=len(entries),samples=sum(v['samples'] for v in entries),bands=['bed elevation m','water surface m'],nodata=NO)
    rec=publish(root,'fjords-gis-mosaic-'+key,{dest:(path,file_identity(path))},summary,policy,work)
    with rasterio.open(root/dest) as vrt:
        assert vrt.width==w and vrt.height==h and vrt.count==2
        for v in entries:
            ry,rx=v['region'];f=root/v['file']
            with rasterio.open(f) as item:
                win=Window(S//2,S//2,5,5)
                np.testing.assert_array_equal(item.read(window=win),vrt.read(window=Window((rx-x0)*S+win.col_off,(ry-y0)*S+win.row_off,5,5)))
    return dict(**summary,release=rec['manifest'])

def main(work,out):
    start=time.monotonic()
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);root=Path(policy['destination']);work.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    build=load_json(HERE.parent/'nc29/build_r1/out/BUILD.json');key=build['atlas'];expected=build['total_regions']
    tiles={}
    for receipt in sorted((root/'releases').glob('fjords-gis-'+key+'-*.json')):tiles.update(load_json(receipt)['summary']['tiles'])
    files={};pending={};last=None
    def flush():
        if not pending:return
        batch=hashlib.sha256(json.dumps(sorted(pending)).encode()).hexdigest()[:12]
        publish(root,f'fjords-gis-{key}-{batch}',files,dict(tiles=pending),policy,work)
        tiles.update(pending)
        for p,_ in files.values():p.unlink()
        files.clear();pending.clear()
    while time.monotonic()-start<355:
        worklist=[]
        for receipt in sorted((root/'releases').glob(f'fjord-atlas-{key}-*.json')):
            name=receipt.stem.rsplit('-',1)[-1]
            if name not in tiles and name not in pending:worklist.append((name,receipt))
        if not worklist:
            flush()
            if len(tiles)==expected:break
            time.sleep(3);continue
        for name,receipt in worklist:
            record=load_json(receipt);row=record['summary'];src=root/row['tile']
            assert file_identity(src)==record['files'][row['tile']]
            entry=dict(region=row['region'],samples=row['role_counts'][1]);pending[name]=entry
            if entry['samples']:
                path=work/(name+'.tif');target=f'terrain/fjords/s13/atlas-{key}/geotiff/{path.name}'
                assert convert(src,path,row['region'])==entry['samples'];entry['file']=target;files[target]=(path,file_identity(path))
            if len(pending)>=8:flush()
            if time.monotonic()-start>=355:break
        flush()
    flush()
    if len(tiles)==expected:last=mosaic(work,root,policy,key,tiles)
    (out/'EXPORT.json').write_text(json.dumps(dict(atlas=key,total=expected,converted=len(tiles),mosaic=last),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('out','work'):p.add_argument('--'+k,required=True,type=Path)
    a,_=p.parse_known_args();main(a.work,a.out)
