"""Georeference the verified northern shelf for the same ArcGIS projection as the southeastern one."""
import numpy as np
import rasterio
from rasterio.transform import from_origin
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from cearoi_native_geom_v1 import NativeTransform
from shelf import project,inverse
from survey import EV,TRANSFORM

def write(work,out,data,policy,store,save):
    source=load_json(EV/'no30/check_r1/out/VERIFIED.json')
    doc=load_json(store/source['restart'])
    assert file_identity(store/source['installed'])==load_json(store/'releases/r13-northern-shelf-blend-v1.json')['files'][source['installed']]
    tf=NativeTransform.from_json(data/TRANSFORM)
    face=np.array(doc['face_native_yx']);m=np.array(doc['native_to_along_across_m'])
    ll=np.array(tf.latlon(*face))
    step=np.array([np.array(tf.latlon(*(face+q)))-ll for q in np.eye(2)])
    def xy(a,c):
        native=np.stack(np.broadcast_arrays(a,c),axis=-1)@np.linalg.inv(m)+face
        lat,lon=tf.latlon(native[...,0],native[...,1])
        return project(lat,lon)
    with np.load(store/source['installed']) as src:
        a,c=src['along_m'],src['across_m']
        cc,aa=np.where(np.isfinite(src['bed_m']))
        centre=xy(a[aa],c[cc])
        left,low=np.floor((centre.min(axis=0)-350)/250)*250
        right,top=np.ceil((centre.max(axis=0)+350)/250)*250
        w=int((right-left)/250);h=int((top-low)/250)
        r,j=np.indices((h,w))
        x=left+(j+.5)*250;y=top-(r+.5)*250
        lat,lon=inverse(x,y)
        ac=(np.stack((lat,lon),axis=-1)-ll)@np.linalg.inv(step)@m
        ia=np.floor((ac[...,0]-a[0])/250+.5).astype(int);ic=np.floor((ac[...,1]-c[0])/250+.5).astype(int)
        good=(ia>=0)&(ia<len(a))&(ic>=0)&(ic<len(c))
        ic=ic.clip(0,len(c)-1);ia=ia.clip(0,len(a)-1)
        good&=np.isfinite(src['bed_m'][ic,ia])
        z=np.full((3,h,w),-9999.,np.float32)
        for i,key in enumerate(('bed_m','stage_m','scour_m')):
            z[i,good]=src[key][ic[good],ia[good]]
    name='terrain/fjords/r13-1/northern-shelf-blend-250m.tif'
    with rasterio.open(store/'terrain/fjords/r13-2/southeastern-trough-and-shelf-edge-250m.tif') as se:crs=se.crs
    path=work/'northern.tif'
    with rasterio.open(path,'w',driver='GTiff',width=w,height=h,count=3,crs=crs,transform=from_origin(left,top,250,250),
            dtype='float32',nodata=-9999.,tiled=True,compress='deflate',predictor=3) as ds:
        ds.write(z)
        for k,lab in enumerate(('Terrain or bed elevation (m)','Water surface (m)','Glacial incision below local shelf (m)'),1):
            ds.set_band_description(k,lab);ds.set_band_unit(k,'m')
    with rasterio.open(path) as ds:
        assert ds.crs==crs and np.array_equal(ds.read(),z)
        assert (z[1,good]==0).all() and (z[2,good]==0).any()
    summary=dict(geotiff=name,canonical_chart=source['installed'],shelf_restart=source['restart'],
                 registry=declared.record()['registry_sha256'],projected_wet_samples=int(good.sum()),
                 sampling='Nearest occupied original 250 m chart sample on northern LP Lambert grid.')
    rec=publish(store,'r13-northern-shelf-gis-v1',{name:(path,file_identity(path))},summary,policy,work)
    save(out/'GIS.json',dict(status='PASS',release=rec,**summary))
