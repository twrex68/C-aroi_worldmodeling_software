"""Register the author's general island outlines from two map scales."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import splprep,splev
from PIL import Image
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_break_island_direction_v1.json'

def boundary(mask):
    # Directed pixel edges around a filled component; keep the outer cycle.
    h,w=mask.shape;edges={}
    for y,x in zip(*np.nonzero(mask)):
        for dy,dx,p,q in [(-1,0,(x,y),(x+1,y)),(0,1,(x+1,y),(x+1,y+1)),(1,0,(x+1,y+1),(x,y+1)),(0,-1,(x,y+1),(x,y))]:
            yy,xx=y+dy,x+dx
            if yy<0 or xx<0 or yy>=h or xx>=w or not mask[yy,xx]:edges[p]=q
    loops=[]
    while edges:
        first=next(iter(edges));cur=first;loop=[]
        while cur in edges:
            loop.append(cur);cur=edges.pop(cur)
            if cur==first:break
        if cur==first:loops.append(np.array(loop,float))
    return max(loops,key=len)

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    marked=Image.open(paths['author_image']).convert('RGB');mw,mh=marked.size
    baseline=Image.open(paths['base_plate']).convert('RGB').resize(marked.size,Image.Resampling.LANCZOS)
    rgb=np.asarray(marked).astype(np.int16);orig=np.asarray(baseline).astype(np.int16)
    dark=(rgb.mean(axis=-1)<90)&((orig.mean(axis=-1)-rgb.mean(axis=-1))>43)&((rgb.max(axis=-1)-rgb.min(axis=-1))<50)
    plate=load_json(paths['map_record']);scale=np.array([mw/2560,mh/2940]);rows=[];diagnostics=[]
    for panel_index,panel in enumerate(plate['map_panels']):
        x,y,w,h=panel['rect_px'];x0,y0=np.ceil(np.array([x,y])*scale+4).astype(int);x1,y1=np.floor(np.array([x+w,y+h])*scale-4).astype(int)
        ink=dark[y0:y1,x0:x1];ink=ndi.binary_closing(ink,np.ones((3,3),bool));labels,n=ndi.label(ink,np.ones((3,3),bool))
        for component,slice_ in enumerate(ndi.find_objects(labels),1):
            if slice_ is None:continue
            cut=labels[slice_]==component;count=int(cut.sum());filled=ndi.binary_fill_holes(cut);area=int(filled.sum());height,width=cut.shape
            diagnostics.append(dict(panel=panel_index,component=component,pixels=count,filled=area,bbox_image_xy=[int(v) for v in [x0+slice_[1].start,y0+slice_[0].start,x0+slice_[1].stop,y0+slice_[0].stop]]))
            if count<18 or area<35 or area/count<1.25 or min(height,width)<5:continue
            # Trace and smooth the broad pen outline; the author did not lock
            # literal ink pixels. Keep the raw polygon for later comparisons.
            pp=boundary(filled)+[x0+slice_[1].start,y0+slice_[0].start]
            e0,e1,n0,n1=panel['bounds_east_north_km'];full=pp/scale
            en=np.c_[e0+(full[:,0]-x)/w*(e1-e0),n1-(full[:,1]-y)/h*(n1-n0)]
            signed=.5*np.sum(en[:,0]*np.roll(en[:,1],-1)-en[:,1]*np.roll(en[:,0],-1))
            if signed<0:en=en[::-1]
            arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([en,en[0]]),axis=0),axis=1))]
            out=np.c_[np.interp(np.linspace(0,arc[-1],512,endpoint=False),arc,np.r_[en[:,0],en[0,0]]),np.interp(np.linspace(0,arc[-1],512,endpoint=False),arc,np.r_[en[:,1],en[0,1]])]
            # Half a pen-width inset is approximate; broad naturalization follows.
            smooth=ndi.gaussian_filter1d(out,2.,axis=0,mode='wrap')
            area_km2=.5*abs(np.sum(smooth[:,0]*np.roll(smooth[:,1],-1)-smooth[:,1]*np.roll(smooth[:,0],-1)))
            rows.append(dict(panel=panel_index,component=component,source_outline_image_xy=pp.tolist(),outline_east_north_km=smooth.tolist(),general_area_km2=area_km2,centroid_east_north_km=smooth.mean(axis=0).tolist(),bbox_east_north_km=[float(smooth[:,0].min()),float(smooth[:,0].max()),float(smooth[:,1].min()),float(smooth[:,1].max())]))
    rows.sort(key=lambda r:-r['general_area_km2'])
    for i,r in enumerate(rows):
        r['id']=f'BI{i+1:02d}';r['size_class']='largest' if i==0 else ('large' if r['general_area_km2']>=10 else 'small');r['target_mean_height_above_upstream_water_m']={'largest':100,'large':80,'small':25}[r['size_class']]
    checks=dict(ten_marked_islands_registered=len(rows)==10,six_full_panel_outlines=sum(r['panel']==0 for r in rows)==6,four_inset_outlines=sum(r['panel']==1 for r in rows)==4,three_large_one_largest_six_small=[sum(r['size_class']==s for r in rows) for s in ['largest','large','small']]==[1,3,6])
    dest=report.with_name('CARRAND_BREAK_ISLAND_REGISTRATION_v2.json');write_new_json(dest,dict(schema='carrand-break-island-registration-v2',inputs=cfg['inputs'],image_size_px=[mw,mh],image_scale_xy=scale.tolist(),islands=rows,checks={k:bool(v) for k,v in checks.items()},diagnostics=diagnostics,scope='General author shapes and positions, correctly registered from the full map and detail inset. Geometry remains a design guide; natural coasts and terrain are not yet generated. Upstream water is the proposed height reference where an island crosses a fall.'))
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),islands=[{k:r[k] for k in ['id','panel','size_class','general_area_km2','centroid_east_north_km','bbox_east_north_km']} for r in rows]))

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker))
