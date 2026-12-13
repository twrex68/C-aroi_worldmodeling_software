"""Independently reopen the diagnostic rasters and reassemble saved heights."""
import json
import os
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window
from world_model.evidence.va112.growth_audit import identity
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared


def verify_pin(pin):
    file=Path(pin['path'])
    assert identity(file)==pin['sha256'] and file.stat().st_size==pin['bytes']
    return file


def shade(z):
    gy,gx=np.gradient(z,50.)
    light=(.42*gx+.57*gy+.70)/np.sqrt(1.+gx*gx+gy*gy)
    bright=np.clip(1.+.64*(light-.70),.58,1.27)
    stops=[0,100,250,500,800,1200,1800,2800,4000]
    palette=np.array([[191,189,157],[176,179,145],[158,165,135],[155,157,136],
        [177,173,151],[214,206,183],[232,227,209],[243,239,226],[249,247,240]])
    colors=np.stack([np.interp(z-110.,stops,palette[:,k]) for k in range(3)],axis=0)
    return np.uint8(np.clip(colors*bright[None,:,:],0,255))[:,::-1,:]


def main(args):
    assert declared.record()['declaration']['no_world_region']
    base=Path(os.environ.get('CEAROI_VA_EXPORT','F:/LP-terrain/ChatGPT/world_model/evidence/tf111/export_r1/out'))
    manifest=base/'EXPORT.json'
    meta=json.loads(manifest.read_bytes())
    assert meta['no_LP_site_bindings'] and not meta['author_acceptance'] and not meta['F3_qualified']
    for name in ('reference_F3','reference_boulder','comparison'):
        verify_pin(meta[name])
    rows=[]
    for record in meta['outputs']:
        source=verify_pin(record['source']); elev=verify_pin(record['elevation']); rgb=verify_pin(record['shaded_relief'])
        assert elev.parent==rgb.parent and elev.parent.parent==base.resolve()
        with np.load(source) as data:
            z=data['height_m']; axis=data['axis_m']; fixed=data['fixed']; heights=data['fixed_height_m']
        with rasterio.open(elev) as dem, rasterio.open(rgb) as relief:
            assert dem.crs==relief.crs and dem.crs.to_wkt().startswith('LOCAL_CS')
            assert dem.transform==relief.transform
            assert list(dem.transform)[:6]==[50.,0.,axis[0]-25.,0.,-50.,axis[-1]+25.]
            assert dem.dtypes==('float64',) and dem.units==('m',)
            assert dem.nodata==-9999. and dem.overviews(1)==[2,4,8]
            assert tuple(dem.shape)==z.shape and not np.any(dem.read_masks(1)==0)
            np.testing.assert_array_equal(dem.read(1),z[::-1])
            np.testing.assert_array_equal(dem.read(1)[::-1][fixed],heights[fixed])
            assert dem.tags()['SOURCE_SHA256']==record['source']['sha256']
            assert relief.tags()['SOURCE_ELEVATION_SHA256']==record['elevation']['sha256']
            assert relief.dtypes==('uint8','uint8','uint8') and tuple(relief.shape)==z.shape
            np.testing.assert_array_equal(relief.read(),shade(z))
            replay=np.empty(z.shape)
            for _,win in dem.block_windows(1):
                offsets=win.toslices(); replay[offsets]=dem.read(1,window=win)
            np.testing.assert_array_equal(replay,z[::-1])
            s=z.shape[0]//4
            left=dem.read(1,window=Window(0,0,3*s,3*s))
            right=dem.read(1,window=Window(s,s,3*s,3*s))
            np.testing.assert_array_equal(left[s:,s:],right[:2*s,:2*s])
            rows.append(dict(family=record['family'],shape=list(z.shape),spacing_m=50,
                             fixed_heights=int(fixed.sum()),overlay_pixels=int((2*s)**2),
                             block_reassembly_bit_exact=True,full_elevation_bit_exact=True,shade_bit_exact=True,
                             elevation_wkt=dem.crs.to_wkt(),bounds_m=list(dem.bounds)))
    write(args.out/'RASTER_READBACK.json',dict(source=str(manifest),records=rows,
              same_solve_window_readback=True,constructor_resume_execution=False))


if __name__ == '__main__':
    dispatch(main)
