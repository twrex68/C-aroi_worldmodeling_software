"""Assemble the marked LP fjords, revised sills, dry valley floors and surfaces in a single GIS entry point."""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
import posixpath
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from rasterio.windows import Window
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent;E=HERE.parent
S=4096;NO=np.float32(-9999);P=50.;R=10512070.;N=np.sin(np.deg2rad(70))
T0=np.tan(np.pi/4+np.deg2rad(70)/2);F=np.cos(np.deg2rad(70))*T0**N/N;RHO0=R*F/T0**N
def project(lat,lon):
    rho=R*F/np.tan(np.pi/4+np.deg2rad(lat)/2)**N;ang=N*np.deg2rad(lon-68)
    return (rho*np.cos(ang)-RHO0)/P,rho*np.sin(ang)/P
def inverse(y,x):
    rho=np.hypot(x*P,y*P+RHO0)
    return np.rad2deg(2*np.arctan((R*F/rho)**(1/N))-np.pi/2),68+np.rad2deg(np.arctan2(x*P,y*P+RHO0)/N)
def surface(path,window,beds,water,crs):
    y,x,h,w=window
    with rasterio.open(path,'w',driver='GTiff',height=h,width=w,count=2,dtype='float32',crs=crs,transform=Affine(50,0,50*x,0,-50,-50*y),nodata=float(NO),tiled=True,blockxsize=128,blockysize=128,compress='deflate',predictor=3,SPARSE_OK='TRUE') as dst:
        dst.write(beds,1);dst.write(water,2);dst.set_band_description(1,'Terrain or bed elevation (m)');dst.set_band_description(2,'Water surface (m)')
    with rasterio.open(path) as src:
        assert np.array_equal(src.read(1),beds) and np.array_equal(src.read(2),water)
def add(doc,path,pts,roots):
    x0,y0,w,h=pts
    for n,b in enumerate(doc.findall('VRTRasterBand'),1):
        el=ET.SubElement(b,'ComplexSource')
        ET.SubElement(el,'SourceFilename',relativeToVRT='1').text=path
        ET.SubElement(el,'SourceBand').text=str(n)
        ET.SubElement(el,'SrcRect',xOff='0',yOff='0',xSize=str(w),ySize=str(h))
        ET.SubElement(el,'DstRect',xOff=str(x0-roots[0]),yOff=str(y0-roots[1]),xSize=str(w),ySize=str(h))
        ET.SubElement(el,'NODATA').text=str(NO)
def main(work,out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(E/'rg28/EXTERNAL_RETENTION.json');root=Path(policy['destination'])
    work.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    h=load_json(E/'nc29/build_r1/out/BUILD.json')['atlas']
    gis=load_json(root/f'releases/fjords-gis-mosaic-{h}.json')['summary']
    correction='restart/fjords/s13/f4-f5-canonical-wet-v1.json'
    correction_ref=load_json(root/correction)
    wet_vrt=f'terrain/fjords/s13/atlas-{h}/Fjords-50m-F4-F5-v1.vrt'
    assert correction_ref['canonical_vrt']==wet_vrt and file_identity(root/wet_vrt)==correction_ref['canonical_vrt_identity']
    source=root/wet_vrt;doc=ET.parse(source).getroot()
    x0,_,_,y0,_,_=map(float,doc.findtext('GeoTransform').split(','));gx0=int(x0/50);gy0=int(-y0/50)
    crs=CRS.from_wkt(doc.findtext('SRS'));shape=(int(doc.attrib['rasterYSize']),int(doc.attrib['rasterXSize']))
    for b in doc.findall('VRTRasterBand'):b.find('Description').text=('Terrain or bed elevation (m)' if b.attrib['band']=='1' else 'Water surface (m)')
    tf=NativeTransform.from_json(data/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json')
    lat0,lon0=tf.latlon(0,0);lat1,_=tf.latlon(1,0);_,lon1=tf.latlon(0,1)
    count=Counter();areas=Counter()
    inlet=load_json(root/'restart/fjords/s13/revised-795-dry-valley-v1.json')
    versions=sorted((root/'restart/fjords/s13').glob('exposed-thalwegs-v*.json'),key=lambda path:int(path.stem.rsplit('v',1)[-1]))
    upper=load_json(versions[-1]);upper_ref=versions[-1].relative_to(root).as_posix()
    head=upper['terrain']
    flank_ref='restart/fjords/s13/revised-795-dry-flanks-v1.json'
    flank='terrain/fjords/s13/revised-795-dry-flanks-50m.npz'
    localid=hashlib.sha256(json.dumps([file_identity(source),file_identity(root/inlet['terrain']),file_identity(root/head),file_identity(root/flank),file_identity(Path(__file__))],sort_keys=True).encode()).hexdigest()[:14]
    prefix=f'terrain/fjords/s13/combined-{localid}/'
    for path in doc.findall('.//SourceFilename'):
        if path.attrib.get('relativeToVRT')!='1':raise ValueError('Nonportable wet tile source')
        portable=posixpath.normpath(posixpath.join(posixpath.dirname(wet_vrt),path.text))
        path.text=posixpath.relpath(portable,prefix)
    entries={};files={};records=[]
    def write(name,win,a,b):
        path=work/(name+'.tif');y,x,ny,nx=win
        if not (0<=y-gy0 and y+ny-gy0<=shape[0] and 0<=x-gx0 and x+nx-gx0<=shape[1]):raise ValueError('Outside broad mosaic')
        surface(path,win,a,b,crs);dest=prefix+path.name
        files[dest]=(path,file_identity(path));records.append(dict(file=dest,window=win,beds=int((a!=NO).sum()),water=int((b!=NO).sum())))
        add(doc,path.name,(x,y,nx,ny),(gx0,gy0))
    for n in (1,2):
        meta=load_json(root/f'restart/fjords/r13-{n}/revised-grid.json')
        face=np.array(meta['face_native_yx']);mat=np.array(meta['native_to_along_across_m'])
        for layer in ('shelf','mouth'):
            with np.load(root/meta['products'][layer]) as zz:
                along,across,has,bed=zz['along_m'],zz['across_m'],zz['has_valley_bed'],zz['bed_m']
            d=along[1]-along[0]
            corners=np.array([[s,t] for s in [along[0]-d,along[-1]+d] for t in [across[0]-d,across[-1]+d]])@np.linalg.inv(mat)+face
            rr,cc=project(*tf.latlon(*corners.T));lo=np.floor([min(rr)-4,min(cc)-4]).astype(int);hi=np.ceil([max(rr)+5,max(cc)+5]).astype(int)
            outbed=np.full(tuple(hi-lo),NO,np.float32);outstage=outbed.copy()
            for iy in range(0,len(outbed),128):
                yy,xx=np.mgrid[lo[0]+iy:min(hi[0],lo[0]+iy+128),lo[1]:hi[1]]
                la,ln=inverse(yy+.5,xx+.5);y=(la-lat0)/(lat1-lat0);x=(ln-lon0)/(lon1-lon0)
                delta=np.stack((y-face[0],x-face[1]),axis=-1)@mat
                j=np.floor((delta[:,:,0]-along[0])/d+.5).astype(int);i=np.floor((delta[:,:,1]-across[0])/d+.5).astype(int)
                ok=(j>=0)&(j<len(along))&(i>=0)&(i<len(across));i=np.clip(i,0,len(across)-1);j=np.clip(j,0,len(along)-1);ok&=has[i,j]
                outbed[iy:iy+len(yy)][ok]=bed[i[ok],j[ok]];outstage[iy:iy+len(yy)][ok]=0.
            write(f'R13-{n}-{layer}',list(map(int,[*lo,*(hi-lo)])),outbed,outstage)
    with np.load(root/inlet['terrain']) as a,np.load(root/head) as b,np.load(root/flank) as c:
        points=np.concatenate((a['dry_grid_rc'],b['grid_rc'],c['grid_rc']))
        height=np.concatenate((a['dry_height_m'],b['height_m'],c['height_m']))
        inlet_wet=a['inlet_grid_rc'];waterbed=a['inlet_bed_m']
    # All three added civil-grid layers use the exact same global 50 m centres.
    codes=points[:,0].astype(np.int64)*10000000+points[:,1]
    if len(np.unique(codes))!=len(codes):raise ValueError('Duplicate observed dry sample')
    if np.isin(inlet_wet[:,0].astype(np.int64)*10000000+inlet_wet[:,1],codes).any():raise ValueError('Dry and tidal samples overlap')
    la,ln=inverse(points[:,0]+.5,points[:,1]+.5)
    ny=np.floor((la-lat0)/(lat1-lat0)+.5).astype(int);nx=np.floor((ln-lon0)/(lon1-lon0)+.5).astype(int)
    keys=(ny//96)*100+nx//96
    rho=R*F/np.tan(np.pi/4+np.deg2rad(la)/2)**N;scale=N*rho/(R*np.cos(np.deg2rad(la)))
    for code in np.unique(keys):
        mask=keys==code;name=f'{code//100}/{code%100}';count[name]=int(mask.sum());areas[name]=float((.0025/scale[mask]**2).sum())
    wet=np.r_[np.zeros(len(points),bool),np.ones(len(inlet_wet),bool)]
    points=np.vstack((points,inlet_wet));vals=np.r_[height,waterbed]
    groups=(points[:,0]//1024).astype(np.int64)*1000000+points[:,1]//1024
    with rasterio.open(source) as base:
        for k in np.unique(groups):
            selected=groups==k;rc=points[selected];lo=rc.min(axis=0);hi=rc.max(axis=0)+1;off=rc-lo
            a=np.full(tuple(hi-lo),NO,np.float32);b=a.copy();a[tuple(off.T)]=vals[selected];b[tuple(off[wet[selected]].T)]=0.
            bw=base.read(2,window=Window(int(lo[1])-gx0,int(lo[0])-gy0,int(hi[1]-lo[1]),int(hi[0]-lo[0])))
            assert not np.any((bw!=NO)&(a!=NO)&(b==NO)),'Dry floor collides with an active fjord water level'
            write(f'valley-r{lo[0]}-c{lo[1]}',list(map(int,[*lo,*(hi-lo)])),a,b)
    vrt=work/'LP-northern-fjords-50m.vrt';ET.indent(doc);ET.ElementTree(doc).write(vrt,encoding='utf-8',xml_declaration=True)
    dest=prefix+vrt.name;files[dest]=(vrt,file_identity(vrt))
    row=dict(gis_mosaic=dest,static_wet_atlas=gis['gis_mosaic'],present_inlet='restart/fjords/s13/revised-795-dry-valley-v1.json',upper_valleys=upper_ref,sources=records,dry_samples_by_block=dict(count),dry_area_by_block_km2=dict(areas),dry_samples_total=sum(count.values()),inlet_samples=len(inlet_wet),r13_resampling='Nearest source centre for GIS display only. The original R13 sills and 50 m mouth and 250 m shelf products remain the physical reference.')
    row['revised_dry_banks']=flank_ref
    row['corrected_wet_mosaic']=wet_vrt
    row['corrected_wet_index']=correction
    assert (root/flank_ref).is_file()
    result=publish(root,'fjords-integrated-gis-'+localid,files,row,policy,work)
    sills=[]
    with rasterio.open(root/dest) as mosaic:
        for ix in np.linspace(0,len(points)-1,min(200,len(points)),dtype=int):
            gy,gx=points[ix]
            obs=mosaic.read(window=Window(int(gx)-gx0,int(gy)-gy0,1,1))[:,0,0]
            assert obs[0]==np.float32(vals[ix]) and obs[1]==(np.float32(0) if wet[ix] else NO),(points[ix],obs)
        for number in (1,2):
            mouth=load_json(root/f'restart/fjords/r13-{number}/revised-grid.json')
            yy,xx=project(*tf.latlon(*mouth['face_native_yx']))
            local=mosaic.read(window=Window(int(np.floor(xx))-gx0-1,int(np.floor(yy))-gy0-1,3,3))
            at_sill=(local[1]==0)&(np.abs(local[0]-mouth['face_bed_m'])<=.05)
            if not at_sill.any():raise ValueError('Missing revised sill on the projected GIS grid')
            match=np.unravel_index(np.argmin(np.where(at_sill,abs(local[0]-mouth['face_bed_m']),np.inf)),at_sill.shape)
            sills.append(dict(mouth=number,original_sill_m=mouth['face_bed_m'],projected_sill_sample_m=float(local[0][match]),water_m=float(local[1][match]),native_offshore_axis_minimum_m=mouth['lowest_offshore_axis_bed_m']))
    (out/'GIS.json').write_text(json.dumps(dict(status='PASS',release=result['manifest'],projected_r13_sills=sills,**row),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('out','work'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args()
    try:
        main(a.work,a.out)
    except Exception:
        import traceback
        a.out.mkdir(exist_ok=True,parents=True)
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
