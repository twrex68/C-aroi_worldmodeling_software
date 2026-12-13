"""Measure the exact southeastern source face and join to the next projected terrain cells."""
import numpy as np
import rasterio
from scipy.ndimage import label
from rasterio.windows import Window
from shelf import project,inverse
from world_model.safe_io import file_identity,load_json

def check(work,out,store,meta,model,save):
    c=model.fixed
    x=np.full_like(c,model.end)
    face=np.column_stack([x,c])@np.linalg.inv(model.mat)+model.face
    lats,lons=((face-model.face)@model.ll+model.geo).T
    xy=project(lats,lons)
    _,_,z,_,_,_,_=model.evaluate(*xy.T)
    err=np.max(np.abs(z-model.seam[model.valid]))
    assert err<.0001,err
    with rasterio.open(store/'terrain/fjords/r13-2/southeastern-trough-and-shelf-edge-250m.tif') as ds:
        start=model.xy[:12]
        centre=np.array(list(ds.sample(start,indexes=1)))[:,0]
        assert (centre[2:]<0).all() and (centre[2:]!=-9999).all()
        logs=[]
        for step in (250.,500.,1000.):
            cross=np.column_stack([x+step,c])@np.linalg.inv(model.mat)+model.face
            lat,lon=((cross-model.face)@model.ll+model.geo).T
            p=project(lat,lon)
            val=np.array(list(ds.sample(p,indexes=1)))[:,0]
            finite=val!=-9999
            logs.append(dict(seaward_m=step,occupied=int(finite.sum()),total=len(val),
                             maximum_difference_from_control_m=float(abs(val[finite]-model.seam[model.valid][finite]).max())))
        r,c0=ds.index(*model.xy[0]);win=Window(c0-60,r-60,120,120)
        band=ds.read(1,window=win);cc,_=label(band!=-9999,np.ones((3,3)))
        i,j=ds.index(*model.xy[5]);root=cc[i-(r-60),j-(c0-60)]
        assert root
        # Each individual source-face sample must touch the same constructed bed
        # across the new 250 m lattice. One diagonal accounts for grid rotation.
        missing=[]
        for k,(xx,yy) in enumerate(xy):
            i,j=ds.index(xx,yy);i-=r-60;j-=c0-60
            if not np.any(cc[i-1:i+2,j-1:j+2]==root):missing.append(k)
        assert not missing,missing
    save(out/'FACE.json',dict(status='PASS',source_controls=len(xy),analytical_max_error_m=float(err),
         projected_cells_touch_all_controls=True,first_centre_stages='marine',near_face_rows=logs))
