"""Signed regional shelf samples and the coastal strip adjoining a surveyed fjord bay."""
import numpy as np
import rasterio
from rasterio.transform import array_bounds
from rasterio.warp import reproject, transform_bounds
from scipy import ndimage as nd
from world_model.safe_io import file_identity,load_json

CHARTS=(('releases/r13-northern-shelf-gis-v1.json','terrain/fjords/r13-1/northern-shelf-blend-250m.tif'),
        ('releases/r13-southeastern-shelf-edge-v1.json','terrain/fjords/r13-2/southeastern-trough-and-shelf-edge-250m.tif'))

def shelf(store,aff,shape,crs):
    """Return nearest measured shelf samples for display, preserving native product ownership."""
    left,bottom,right,top=array_bounds(*shape,aff)
    out=np.full((2,*shape),-9999.,np.float32)
    for manifest,name in CHARTS:
        with rasterio.open(store/name) as src:
            west,south,east,north=transform_bounds(src.crs,crs,*src.bounds)
            if left>east or right<west or bottom>north or top<south:continue
            assert file_identity(store/name)==load_json(store/manifest)['files'][name]
            for band in (1,2):
                reproject(rasterio.band(src,band),out[band-1],src_transform=src.transform,src_crs=src.crs,
                    src_nodata=src.nodata,dst_transform=aff,dst_crs=crs,dst_nodata=-9999.,init_dest_nodata=False)
    valid=out[0]!=-9999.
    assert not np.any(valid ^ (out[1]!=-9999.))
    assert not np.any(valid & ((out[1]!=0.) | (out[0]>=0.)))
    return out

def coastal_strip(wet,bay,distance,reserved):
    """The same connected bay owns its immediate emerged rock face, including offshore skerries."""
    if not bay.any():return np.zeros(wet.shape,bool)
    setback=nd.distance_transform_edt(~bay)*50.
    return (~wet)&(~reserved)&(setback<=1500.)&(distance<26000.)
