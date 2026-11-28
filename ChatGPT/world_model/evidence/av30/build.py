"""Colour the actual LP water and land footprint and show both corrected mouths over their own world."""
import argparse
import json
import os
import traceback
from pathlib import Path
import numpy as np
import rasterio
from rasterio.enums import ColorInterp,Resampling
from rasterio.windows import Window
from PIL import Image
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from export import HERE,NO,tags,add_stats

NATIVE='v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'
TRANSFORM='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
R=10512070.; N=np.sin(np.radians(70.)); T=np.tan(np.pi/4+np.radians(70)/2)
SCALE=R*np.cos(np.radians(70.))*T**N/N

def native_xy(tr,ys,xs,origin,step):
    rho=np.hypot(xs,SCALE/T**N-ys)
    lat=np.degrees(2*np.arctan((SCALE/rho)**(1/N))-np.pi/2)
    lon=68+np.degrees(np.arctan2(xs,SCALE/T**N-ys)/N)
    return (lat-origin[0])/step[0],(lon-origin[1])/step[1]

def draw(path,src,window,classes,charts,tr,origin,step):
    h,w=int(window.height),int(window.width)
    aff=src.window_transform(window)
    palette={'sea':(152,195,203),'lake':(136,195,203),'plain':(204,206,170),'upland':(173,183,145)}
    bins=np.array([0,15,50,100,170,250,500,1000])
    colors=np.array([[137,221,216],[114,207,211],[76,184,202],[48,151,181],[27,115,154],[21,93,136],[15,66,108],[16,53,88]])
    ranges=[[0,np.inf,-np.inf,0.,0.] for _ in range(3)]
    with rasterio.open(path,'w',driver='GTiff',width=w,height=h,count=3,dtype='uint8',crs=src.crs,transform=aff,
                       photometric='RGB',compress='deflate',tiled=True,blockxsize=256,blockysize=256,nodata=0) as dst:
        dst.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue)
        for i in range(0,h,256):
            hh=min(h-i,256)
            for j in range(0,w,512):
                ww=min(w-j,512)
                x=aff.c+(j+np.arange(ww)[None,:]+.5)*aff.a
                y=aff.f+(i+np.arange(hh)[:,None]+.5)*aff.e
                ny,nx=native_xy(tr,y,x,origin,step)
                cy=np.floor(ny+.5).astype(int);cx=np.floor(nx+.5).astype(int)
                inside=(cy>=0)&(cx>=0)&(cy<classes.shape[0])&(cx<classes.shape[1])
                cl=classes[np.clip(cy,0,classes.shape[0]-1),np.clip(cx,0,classes.shape[1]-1)]
                salt=cl<=1
                for face,matrix,aa,ll,charted in charts:
                    offy,offx=ny-face[0],nx-face[1]
                    along=offy*matrix[0,0]+offx*matrix[1,0]
                    across=offy*matrix[0,1]+offx*matrix[1,1]
                    r=np.rint((across-aa[0])/(aa[1]-aa[0])).astype(int)
                    c=np.rint((along-ll[0])/(ll[1]-ll[0])).astype(int)
                    take=(r>=0)&(c>=0)&(r<len(aa))&(c<len(ll))
                    salt[take]=charted[r[take],c[take]]
                img=np.zeros((hh,ww,3),np.uint8)
                img[inside]=palette['plain']
                img[inside&(cl>=4)&(cl<=11)]=palette['upland']
                img[inside&((cl==2)|(cl==3))]=palette['lake']
                img[inside&salt]=palette['sea']
                bed,level=src.read(window=Window(window.col_off+j,window.row_off+i,ww,hh))
                valid=bed!=NO;wet=valid&(level!=NO)
                if wet.any():
                    depths=level[wet]-bed[wet]
                    for k in range(3):img[:,:,k][wet]=np.interp(depths,bins,colors[:,k]).astype('uint8')
                img[valid&~wet]=(192,155,108)
                for k in range(3):add_stats(ranges[k],img[:,:,k][inside|valid])
                dst.write(img.transpose(2,0,1),window=Window(j,i,ww,hh))
        dst.build_overviews([2,4,8,16],Resampling.nearest)
        for k,stats in enumerate(ranges,1):dst.update_tags(k,**tags(stats))
        dst.update_tags(legend='Sage and sand: mapped land classes; muted blue: mapped water without a built bed here; vivid blue: modeled fjord depths; ochre: modeled dry valley. Uncoloured: outside LP. No Earth basemap.')
    return dict(file=str(path),height=h,width=w,pixel_size_m=aff.a,**file_identity(path))

def main(out,work):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    root=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    view=load_json(HERE/'export_r1/out/VIEW.json');folder=Path(view['folder'])
    with np.load(data/NATIVE) as z:classes=z['cls']
    tr=NativeTransform.from_json(data/TRANSFORM)
    origin=np.array(tr.latlon(0,0));step=np.array(tr.latlon(1,1))-origin
    charts=[]
    for i in (1,2):
        reg=load_json(root/f'restart/fjords/r13-{i}/revised-grid.json')
        for key in ('shelf','mouth'):
            with np.load(root/reg['products'][key]) as z:
                charts.append((reg['face_native_yx'],np.array(reg['native_to_along_across_m']),
                               z['across_m'],z['along_m'],z['wet']))
    rows=[]
    work.mkdir(parents=True,exist_ok=True)
    for i,s in enumerate(load_json(HERE.parent/'wc30/arc_r3/out/ARCGIS.json')['sills'],1):
        with rasterio.open(view['terrain_vrt']) as src:
            r,c=src.index(s['x_m'],s['y_m'])
            nm=('Upper' if i==1 else 'Lower')+'-fjord-mouth-50m.tif'
            dest=work/nm
            rows.append(draw(dest,src,Window(c-640,r-480,1280,960),classes,charts,tr,origin,step))
        with rasterio.open(dest) as rgb:
            arr=rgb.read().transpose(1,2,0)
            assert len(np.unique(arr.reshape(-1,3),axis=0))>10
            snap=work/nm.replace('.tif','.png')
            Image.fromarray(arr).resize((960,720),Image.Resampling.LANCZOS).save(snap)
        for f in (dest,snap):
            target=folder/f.name
            if target.exists():assert file_identity(target)==file_identity(f)
            else:
                from shutil import copyfile
                copyfile(f,target)
        rows[-1]['file']=str(folder/nm)
    with rasterio.open(folder/'Northern-fjords-overview-elevation.tif') as src:
        p=work/'Northern-LP-coast.tif'
        rows.append(draw(p,src,Window(0,0,src.width,src.height),classes,charts,tr,origin,step))
    target=folder/p.name
    if target.exists():assert file_identity(target)==file_identity(p)
    else:
        from shutil import copyfile
        copyfile(p,target)
    rows[-1]['file']=str(target)
    (out/'CONTEXT.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('out','work'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.out,a.work)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
