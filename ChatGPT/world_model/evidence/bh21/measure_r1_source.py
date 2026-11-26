"""Local class-supported transect. Elevations come only from the orthometric rasters."""
import hashlib
import json
import math

import numpy as np
import rasterio
from pyproj import CRS, Transformer
from rasterio.windows import Window
from scipy.ndimage import distance_transform_edt, gaussian_filter

from acquire import LAND, ROUND, outdir, save
from support import DEM_OUT, pdal

TILE = ROUND / 'support_r2/out/sample.copc.laz'
DIRECTIONS = np.arange(-500, 501, dtype=int)


def horizontal(value):
    crs = CRS.from_user_input(value)
    return crs.sub_crs_list[0] if crs.is_compound else crs.to_2d()


def count_grids(out, transform, shape, crs):
    metadata = json.loads(pdal(['info', '--metadata', str(TILE)]))['metadata']
    save(out / 'POINT_HEADER.json', metadata)
    src = horizontal(metadata['srs']['wkt'])
    stages = [dict(type='readers.las', filename=str(TILE)),
              dict(type='filters.reprojection', in_srs=src.to_wkt(), out_srs=crs.to_wkt(), tag='projected')]
    h,w = shape
    counts = []
    for number in (2,40):
        stages.extend([dict(type='filters.expression', expression=f'Classification == {number}', inputs=['projected']),
                       dict(type='writers.gdal', filename=str(out / f'class{number}.tif'), resolution=1,
                            output_type='count', binmode=True, data_type='uint32', nodata=0,
                            origin_x=transform.c, origin_y=transform.f-h, width=w, height=h,
                            gdalopts='COMPRESS=DEFLATE')])
    pdal(['pipeline', '--stdin'], input=json.dumps(stages).encode())
    for number in (2,40):
        with rasterio.open(out/f'class{number}.tif') as ds:
            assert ds.shape == shape and ds.transform == transform
            counts.append(ds.read(1))
    return counts


def first_missing(ok):
    gaps = np.flatnonzero(~ok)
    return int(gaps[0]) if gaps.size else len(ok)


def choose(z, ground, bed):
    dg = distance_transform_edt(ground == 0)
    db = distance_transform_edt(bed == 0)
    # The gradient of the smoothed class boundary estimates its local normal.
    field = gaussian_filter(np.clip(dg-db, -25, 25), sigma=10)
    gy,gx = np.gradient(field)
    y,x = np.nonzero((ground > 0) & (db <= 2) & np.isfinite(z))
    best = None
    for r,c in zip(y,x):
        if (r+c) % 4:
            continue
        mag = math.hypot(gy[r,c],gx[r,c])
        if mag < .01:
            continue
        dy,dx = gy[r,c]/mag,gx[r,c]/mag
        rr = np.rint(r+DIRECTIONS*dy).astype(int)
        cc = np.rint(c+DIRECTIONS*dx).astype(int)
        inside = (rr>=0)&(cc>=0)&(rr<z.shape[0])&(cc<z.shape[1])
        rr = np.clip(rr,0,z.shape[0]-1)
        cc = np.clip(cc,0,z.shape[1]-1)
        valid = inside & np.isfinite(z[rr,cc])
        dry = first_missing((valid & (dg[rr,cc]<=2))[500::-1])-1
        wet = first_missing((valid & (db[rr,cc]<=2))[500:])-1
        rank = (min(dry,wet), dry+wet, wet, -int(r), -int(c))
        if best is None or rank > best[0]:
            best = rank, int(r), int(c),dy,dx,dry,wet
    if best is None or best[0][0] < 1:
        raise ValueError('No two-sided transect')
    return best[1:], dg,db


def measure(out):
    bounds = json.loads((TILE.parent/'SELECTION.json').read_text())['selected']['bounds']
    with rasterio.open(DEM_OUT/'rielg_dtm.tif') as dem, rasterio.open(LAND) as land:
        assert dem.res == (1,1) and land.res == (25,25)
        crs = horizontal(dem.crs)
        # A pad of native pixels lets edge returns round into the correct bins.
        r0,c0 = dem.index(bounds[0]-2,bounds[3]+2)
        r1,c1 = dem.index(bounds[2]+2,bounds[1]-2)
        win = Window(c0,r0,c1-c0+1,r1-r0+1)
        transform = dem.window_transform(win)
        z = dem.read(1, window=win, boundless=True, masked=True).filled(np.nan)
        ground,bed = count_grids(out, transform,z.shape,crs)
        assert ground.any() and bed.any()
        (r,c,dy,dx,dry,wet),dg,db = choose(z,ground,bed)
        stages = []
        to_ll = Transformer.from_crs(crs,4326,always_xy=True)
        to_land = Transformer.from_crs(crs,horizontal(land.crs),always_xy=True)
        for s in range(-dry-1,wet+2):
            xx,yy = transform*(c+.5+s*dx,r+.5+s*dy)
            rr,cc = round(r+s*dy),round(c+s*dx)
            lon,lat = to_ll.transform(xx,yy)
            k = dict(m=s,xy=[xx,yy],lonlat=[lon,lat],rc=[rr,cc])
            if 0<=rr<z.shape[0] and 0<=cc<z.shape[1]:
                k.update(z_m=float(z[rr,cc]) if np.isfinite(z[rr,cc]) else None,
                         ground_count=int(ground[rr,cc]),bed_count=int(bed[rr,cc]),
                         ground_distance_m=float(dg[rr,cc]),bed_distance_m=float(db[rr,cc]))
            stages.append(k)
        save(out/'PROFILE.json', stages)
        # Match each dry-side land-cell footprint once. Keep only complete,
        # ground-supported windows with no bed bins. Do not fit a datum offset.
        yy,xx = np.indices(z.shape)
        x,y = transform*(xx+.5, yy+.5)
        lx,ly = to_land.transform(x,y)
        col,row = (~land.transform)*(lx,ly)
        land_cols,land_rows = np.floor(col).astype(int),np.floor(row).astype(int)
        reached = {}
        for k in stages[1:dry+1]:
            lr,lc=land.index(*to_land.transform(*k['xy']))
            reached.setdefault((lr,lc), []).append(k['m'])
        comparison=[]
        for (lr,lc), ss in reached.items():
            mask = (land_cols==lc)&(land_rows==lr)
            count = int(mask.sum())
            val = land.read(1,window=Window(lc,lr,1,1),masked=True)[0,0]
            complete = count == 625 and np.isfinite(z[mask]).all()
            good = bool(complete and not np.ma.is_masked(val) and (dg[mask]<=2).all() and not bed[mask].any())
            entry=dict(land_rc=[lr,lc],chainage=[min(ss),max(ss)],native_pixels=count,
                       valid_pixels=int(np.isfinite(z[mask]).sum()),ground_supported=int((dg[mask]<=2).sum()),
                       bed_occupied=int((bed[mask]>0).sum()),eligible=good)
            if good:
                mean=float(z[mask].mean(dtype='float64'))
                entry.update(usgs_m=float(val),noaa_mean_m=mean,difference_m=mean-float(val))
            comparison.append(entry)
        save(out/'LAND_CELLS.json',comparison)
        run=stages[1:-1]
        hold = [k['difference_m'] for k in comparison if k['eligible']]
        save(out/'SUMMARY.json',dict(
            window_rc=[r0,c0,r1,c1],native_transform=list(transform)[:6],shape=list(z.shape),
            class_counts=[int(ground.sum()),int(bed.sum())],occupied_cells=[int((ground>0).sum()),int((bed>0).sum())],
            land_transform=to_land.description,dem_crs=crs.to_string(),land_crs=str(land.crs),
            dry_run_m=dry,bed_run_m=wet,azimuth_grid_deg=math.degrees(math.atan2(dx,-dy))%360,
            axis_rc_per_m=[dy,dx],start=run[0],transition=run[dry],end=run[-1],stops=[stages[0],stages[-1]],
            bed_z_range_m=[min(k['z_m'] for k in run[dry:]),max(k['z_m'] for k in run[dry:])],
            comparison_cells=len(hold),land_mean_minus_usgs_range_m=[min(hold),max(hold)] if hold else [],
            land_mean_minus_usgs_median_m=float(np.median(hold)) if hold else None,
            ground_only_comparison=True))


if __name__ == '__main__':
    measure(outdir())
