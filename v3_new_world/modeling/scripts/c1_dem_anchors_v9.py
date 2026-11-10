#!/usr/bin/env python3
"""
c1_dem_anchors_v1.py -- Stage A (architecture §A; R85-1 ADQ-81): Earth calibration anchors per terrain family,
measured on NOAA ETOPO 2022 30" windows resampled to OUR sheet scales, with the SAME instruments the terrain gates
use on the Cëaroi sheets (cearoi_f5_metrics_v1: band_rms, network_stats, ridge_continuity).

    python c1_dem_anchors_v1.py --windows <etopo windows generation dir> --out <new generation dir>

Per window, per scale s in SCALES_KM (0.5, 1.0, 1.5, 2.0 km/px; our sheets run 0.44-2.10), per mask
("core": land >= 5 km from the sea and >= 15 km from the window edge; "relief_core": the core cells whose 30-km local
relief is at or above the core median -- the mountain half of the window):
  * band relief RMS, DoG bands (2-6), (3-6), (6-15), (15-40) km   [F5 band_rms; R1.BANDS_KM + the 2-6 band of §A]
  * local relief (max - min in a square of side 10 / 30 km): median, p90
  * drainage density at the 40 km2 channel threshold (km/km2, D8 on the resampled bed, F5 network kernels) and the
    implied valley spacing 1 / (2 Dd)
  * crest continuity (F5 ridge_continuity, sigma 4 px): components, mean and max crest length (km)
  * hypsometric integral (mean - min) / (max - min)
  * the dissected-vs-hull mean deficit: mean(grey closing (square side 10 / 30 km) - z)  [the ADQ-80 number]
  * elevation mean / p99
The sea is set to 0 m after resampling (the Cëaroi sheets carry the sea at 0; bathymetry never enters a land metric).
Resampling: Earth 30" cell = (1/120) deg x 111.195 km (NS) and x cos(lat_centre) (EW); Gaussian anti-alias
prefilter sigma = 0.5 s / cell per axis, then linear zoom to the metric grid.
Outputs: anchors.json (windows x scales x masks, + a family table), a fixed-transfer plate of every window at
1 km/px (the intermediary, master prompt §1), and the parameters.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_render_v1 as RD

KM_PER_DEG_EARTH = 111.195
CELL_DEG = 1.0 / 120.0
SCALES_KM = (0.5, 1.0, 1.5, 2.0)
BANDS = ((2, 6), (3, 6), (6, 15), (15, 40))
ACC0_KM2 = 40.0


def resample(z, lat_c, s):
    ns = CELL_DEG * KM_PER_DEG_EARTH
    ew = ns * np.cos(np.radians(lat_c))
    zz = ndimage.gaussian_filter(z.astype(np.float64), (max(0.0, 0.5 * s / ns), max(0.0, 0.5 * s / ew)))
    return ndimage.zoom(zz, (ns / s, ew / s), order=1)


def metrics(z, s, mask, land, outlets):
    import cearoi_erosion_v4 as E4
    import cearoi_f5_metrics_v1 as F5
    out = {}
    if mask.sum() < 50:
        return dict(n_cells=int(mask.sum()), note="too few cells")
    out["n_cells"] = int(mask.sum())
    out["band_rms_m"] = {k: round(v, 2) for k, v in F5.band_rms(z, s, BANDS, mask).items()}
    for L in (10, 30):
        n = max(3, int(round(L / s)) | 1)
        rel = ndimage.maximum_filter(z, n) - ndimage.minimum_filter(z, n)
        out[f"local_relief_{L}km_m"] = dict(median=round(float(np.median(rel[mask])), 1),
                                            p90=round(float(np.percentile(rel[mask], 90)), 1))
        clo = ndimage.grey_closing(z, size=(n, n))
        out[f"hull_deficit_{L}km_m"] = round(float((clo - z)[mask].mean()), 1)
    H, W = z.shape
    geom = E4.geom_from_rows(s, s, None, H, W)
    net, chan = F5.network_stats(z, geom, outlets, ACC0_KM2)
    dd = float((chan & mask).sum()) * s / (float(mask.sum()) * s * s)
    out["drainage_density_km_per_km2"] = round(dd, 4)
    out["valley_spacing_km"] = round(1.0 / (2.0 * dd), 2) if dd > 0 else None
    out["outlet_connected_frac"] = net["outlet_connected_frac"]
    rc = F5.ridge_continuity(z, mask, sigma_px=4.0)
    out["crest_continuity"] = dict(components=rc["components"], mean_len_km=round(rc["mean_len_px"] * s, 1),
                                   max_len_km=round(rc["max_len_px"] * s, 1))
    zm = z[mask]
    out["hypsometric_integral"] = round(float((zm.mean() - zm.min()) / max(zm.max() - zm.min(), 1e-9)), 4)
    out["elev_mean_m"] = round(float(zm.mean()), 1)
    out["elev_p99_m"] = round(float(np.percentile(zm, 99)), 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--windows", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    wd, out = Path(a.windows), Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    man = json.loads((wd / "manifest.json").read_text(encoding="utf-8"))
    res = dict(producer=Path(__file__).name, date=str(date.today()),
               authority="R85-1 (ADQ-81 a) -- architecture §A Stage 0 anchors",
               source=dict(windows_generation=wd.name, citation=man["citation"], url=man["source"]),
               method=dict(scales_km=SCALES_KM, bands_km=BANDS, acc0_km2=ACC0_KM2,
                           masks=dict(core="land, >= 5 km from sea, >= 15 km from the window edge",
                                      relief_core="core cells with 30-km local relief >= the core median"),
                           instruments="cearoi_f5_metrics_v1 band_rms / network_stats / ridge_continuity (the gates' own)",
                           resampling="gaussian prefilter sigma = 0.5 s / cell per axis, linear zoom; Earth 30\" cell "
                                      "111.195/120 km NS, x cos(lat_c) EW"),
               windows={}, families={})
    tiles = []
    for name, w in man["windows"].items():
        d = np.load(wd / w["file"])
        z0 = d["z"].astype(np.float64)
        lat_c = float(np.mean(d["lat"]))
        res["windows"][name] = dict(family=w["family"], bounds_deg=w["bounds_deg"], scales={})
        for s in SCALES_KM:
            z = resample(z0, lat_c, s)
            land = z > 0
            z = np.maximum(z, 0.0)       # the sea at 0 m, as on the Cëaroi sheets (no bathymetry in land metrics)
            H, W = z.shape
            edge = np.ones((H, W), bool); edge[1:-1, 1:-1] = False
            outlets = (~land) | edge
            d_sea = ndimage.distance_transform_edt(land) * s
            d_edge = ndimage.distance_transform_edt(~edge) * s
            core = land & (d_sea >= 5.0) & (d_edge >= 15.0)
            n30 = max(3, int(round(30 / s)) | 1)
            rel30 = ndimage.maximum_filter(z, n30) - ndimage.minimum_filter(z, n30)
            rcore = core & (rel30 >= np.median(rel30[core])) if core.any() else core
            res["windows"][name]["scales"][str(s)] = dict(shape=[H, W], core=metrics(z, s, core, land, outlets),
                                                          relief_core=metrics(z, s, rcore, land, outlets))
            if s == 1.0:
                tiles.append((name, w["family"], z))
        print(f"{name:20s} done; 1 km/px relief_core band 6-15 km "
              f"{res['windows'][name]['scales']['1.0']['relief_core'].get('band_rms_m', {}).get('6-15km')}", flush=True)
    fam = {}
    for name, w in res["windows"].items():
        fam.setdefault(w["family"], []).append(name)
    res["families"] = {f: dict(windows=v) for f, v in fam.items()}
    out.mkdir(parents=True)
    (out / "anchors.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    # plate: every window at 1 km/px, fixed light, fixed tint (no per-image stretch of the tint)
    T = 360
    ims = []
    for name, fam_, z in tiles:
        img = RD.render(np.where(z > 0, z, -1.0), 1.0)
        img[z <= 0] = RD.SEA
        h, w = img.shape[:2]
        sc = T / max(h, w)
        im = Image.fromarray(img).resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.BILINEAR)
        cell = Image.new("RGB", (T, T + 30), (250, 250, 250))
        cell.paste(im, (0, 30))
        dr = ImageDraw.Draw(cell)
        dr.text((4, 2), name, fill=(10, 10, 10))
        dr.text((4, 15), f"{fam_}; {w}x{h} km", fill=(60, 60, 60))
        ims.append(np.asarray(cell))
    cols = 4
    rows = [np.concatenate(ims[i:i + cols] + [np.full_like(ims[0], 250)] * (cols - len(ims[i:i + cols])), 1)
            for i in range(0, len(ims), cols)]
    plate = np.concatenate(rows, 0)
    Image.fromarray(plate).save(out / "dem_anchor_windows_1km_plate.png")
    print("anchors written:", out / "anchors.json")




# Read actual DEM bytes/geometry. Discovery is kept distinct from a qualified
# 6–12-example bank PER subclass. High-resolution source imagery and process
# interpretation remain mandatory before ANY terrain shaping or acceptance.
import hashlib
import io
import os
import sys
import zipfile
import cearoi_metric_v1 as PLANET
import cearoi_provenance_v1 as PROV


def _need(value, message):
    if not value:
        raise ValueError('COMPARISON HOLD: ' + message)


def _checked_asset(record, cache):
    p = Path(record['path'])
    _need(p.is_absolute() and p.is_file(), 'absolute existing source required')
    identity = str(p.resolve())
    if identity not in cache:
        cache[identity] = PROV.sha256(p)
    _need(cache[identity] == record['sha256'], 'changed source: ' + identity)
    return p


def _grid(size_km, step_km):
    _need(np.isfinite([size_km,step_km]).all() and size_km > 0 and step_km > 0, 'invalid grid')
    count = round(size_km / step_km)
    _need(count >= 5 and count*count <= 13_000_000 and abs(count*step_km-size_km)<1e-8,
          'physical extent must be exactly divisible by spacing within bounded size')
    a = (np.arange(count)+.5)*step_km-size_km/2
    return np.meshgrid(-a, a, indexing='ij')  # northing, easting; north-up rows



def geotiff_sample_geometry(tags, shape, expected_raster_type=None):
    """Raw TIFF tags -> first sample centre, not a GDAL corner geotransform.

    OGC GeoTIFF: Area (0,0) is a corner; Point (0,0) is a posting.
    Sampling raster values at cell centres requires +0.5 only for raw Area.
    Restrict to explicitly geographic, north-up, degree WGS84 rasters; reject
    unsupported transforms instead of silently treating them as this case.
    """
    _need(34264 not in tags, 'matrix transform requires separate qualification')
    scale=tuple(tags.get(33550,())); tie=tuple(tags.get(33922,()))
    keys=tuple(tags.get(34735,()))
    _need(len(keys)>=4 and keys[0]==1 and len(keys)==4+4*keys[3], 'malformed GeoKey directory')
    ids=[keys[i] for i in range(4,len(keys),4)]
    _need(len(set(ids))==len(ids), 'duplicate GeoKeys')
    decoded={keys[i]:keys[i+3] for i in range(4,len(keys),4) if keys[i+1]==0 and keys[i+2]==1}
    raster_type=decoded.get(1025)
    _need(decoded.get(1024)==2 and decoded.get(2048)==4326
          and decoded.get(2054,9102)==9102, 'requires geographic WGS84 degree coordinates')
    _need(raster_type in (1,2), 'unknown or missing raster registration')
    _need(expected_raster_type is None or raster_type==expected_raster_type, 'raster registration conflicts with source declaration')
    _need(len(scale)==3 and len(tie)==6 and np.isfinite(scale+tie).all()
          and min(scale[:2])>0 and tie[2]==0, 'unsupported GeoTIFF transform')
    _need(len(shape)==2 and min(shape)>1 and np.prod(shape)<=20_000_000, 'invalid or oversized DEM shape')
    offset=.5 if raster_type==1 else 0.
    west=tie[3]+(offset-tie[0])*scale[0]
    north=tie[4]-(offset-tie[1])*scale[1]
    h,w=shape;east=west+(w-1)*scale[0];south=north-(h-1)*scale[1]
    _need(-180<=west<east<=180 and -90<=south<north<=90, 'unsupported wrap or invalid geographic bounds')
    return {'scale':scale,'first_sample_lon_lat':[west,north],
            'raster_type':raster_type,'registration':'PixelIsArea' if raster_type==1 else 'PixelIsPoint',
            'raw_raster_sample_offset':offset,
            'sample_centre_bounds_wgs84':[west,south,east,north],
            'cell_footprint_bounds_wgs84':[west-scale[0]/2,south-scale[1]/2,east+scale[0]/2,north+scale[1]/2]}


def _legacy_source_grid(record, size_km, step_km, cache, collar_km=15.):
    """Centred local metric frame; record sampled coordinates and distortion.

    PixelIsPoint tiepoint is a sample centre, never shifted by half a pixel.
    A metric frame is only a diagnostic view; no terrain source is rewritten.
    """
    path = _checked_asset(record, cache)
    northing, easting = _grid(size_km, step_km)
    if record['format'] in ('copernicus_point_tiff_zip','geographic_geotiff_zip'):
        with zipfile.ZipFile(path) as archive:
            infos = [i for i in archive.infolist() if i.filename == record['member']]
            _need(len(infos)==1 and infos[0].file_size <= 256*2**20, 'ambiguous or oversized ZIP member')
            data = archive.read(infos[0])
        _need(hashlib.sha256(data).hexdigest() == record['member_sha256'], 'changed DEM member')
        with Image.open(io.BytesIO(data)) as im:
            _need(im.format == 'TIFF', 'not TIFF')
            tags = im.tag_v2
            declared=2 if record['format']=='copernicus_point_tiff_zip' else record.get('raster_type')
            _need(declared in (1,2), 'explicit declared raster registration required')
            registration=geotiff_sample_geometry(tags,(im.height,im.width),declared)
            scale=registration['scale'];west,north=registration['first_sample_lon_lat']
            z = np.asarray(im, dtype=np.float64)
            nodata = str(tags.get(42113, '')).strip('\x00')
        _need(z.ndim==2 and z.size<=20_000_000 and np.isfinite(z).all(), 'invalid or oversized DEM')
        if nodata:
            _need(not np.any(z == float(nodata)), 'nodata requires a separately qualified valid-footprint mask')
        lat0, lon0 = map(float, record['centre_wgs84'])
        _need(-90 < lat0 < 90 and -180 <= lon0 <= 180, 'invalid Earth centre')
        latitude = lat0 + northing/KM_PER_DEG_EARTH
        longitude = lon0 + easting/(KM_PER_DEG_EARTH*np.cos(np.radians(lat0)))
        y = (north-latitude)/scale[1]; x = (longitude-west)/scale[0]
        dy = scale[1]*KM_PER_DEG_EARTH
        dx = scale[0]*KM_PER_DEG_EARTH*np.cos(np.radians(lat0))
        _need(step_km >= max(dy,dx), 'source grid cannot prove finer sampled detail')
        sigma = [.5*np.sqrt(max((step_km/v)**2-1,0)) for v in (dy,dx)]
        margin_y, margin_x = [int(np.ceil(4*s))+2 for s in sigma]
        _need(y.min()>=margin_y and y.max()<=z.shape[0]-1-margin_y
              and x.min()>=margin_x and x.max()<=z.shape[1]-1-margin_x, 'incomplete antialias support')
        # Process only source support plus the complete Gaussian/interpolation collar.
        y0=max(0,int(np.floor(y.min()))-margin_y); y1=min(z.shape[0],int(np.ceil(y.max()))+margin_y+1)
        x0=max(0,int(np.floor(x.min()))-margin_x); x1=min(z.shape[1],int(np.ceil(x.max()))+margin_x+1)
        filtered=ndimage.gaussian_filter(z[y0:y1,x0:x1],sigma)
        result=ndimage.map_coordinates(filtered,[y-y0,x-x0],order=1,mode='nearest')
        geo={'kind':'Earth WGS84 raster samples',
             'source_grid_spacing_km_at_centre':[dy,dx], 'source_shape':list(z.shape),
             'registration':registration,
             'sample_centre_bounds_wgs84':registration['sample_centre_bounds_wgs84'],
             'cell_footprint_bounds_wgs84':registration['cell_footprint_bounds_wgs84'],
             'point_registration':registration['raster_type']==2,
             'native_vertical_datum':record.get('vertical_datum','UNKNOWN'),
             'vertical_datum_verified_from_source':False,
             'native_accuracy_qualified':False,
             'source_spacing_is_not_native_accuracy':True}
    elif record['format'] == 'cearoi_native_npy':
        import cearoi_s12_sheet_geom_v1 as SHEET
        z=np.load(path,mmap_mode='r',allow_pickle=False)
        _need(z.ndim==2 and z.dtype.kind=='f', 'unsupported native array')
        geom=SHEET.sheet_geom(record['slug'],*z.shape)
        _need(geom.kind=='affine','polar reprojection needs explicit qualification')
        _need(PROV.sha256(Path(geom.source))==record['geometry_sha256'],'changed geometry registration')
        cy,cx=map(float,record['centre_yx'])
        lat0,lon0=map(float,geom.latlon(cy,cx))
        lat_y,lon_y=map(float,geom.latlon(cy+1,cx));lat_x,lon_x=map(float,geom.latlon(cy,cx+1))
        wrap=lambda value:(value+180)%360-180
        matrix=np.array([[lat_y-lat0,lat_x-lat0],[wrap(lon_y-lon0),wrap(lon_x-lon0)]])
        latitude=lat0+northing/PLANET.KM_PER_DEG
        longitude=lon0+easting/(PLANET.KM_PER_DEG*np.cos(np.radians(lat0)))
        iy,ix=np.linalg.solve(matrix,np.array([(latitude-lat0).ravel(),(longitude-lon0).ravel()]))
        y=iy.reshape(latitude.shape)+cy;x=ix.reshape(latitude.shape)+cx
        native_steps=geom.step_at(cy,cx)
        # Native terrain is NEVER advertised as having gained resolution by interpolation.
        _need(step_km >= max(native_steps), 'native coarse terrain cannot be a 250 m fidelity comparator')
        _need(y.min()>=2 and y.max()<=z.shape[0]-3 and x.min()>=2 and x.max()<=z.shape[1]-3,
              'source window extends beyond native frame')
        y0=int(np.floor(y.min()))-2;y1=int(np.ceil(y.max()))+3
        x0=int(np.floor(x.min()))-2;x1=int(np.ceil(x.max()))+3
        patch=np.asarray(z[y0:y1,x0:x1],dtype=np.float64)
        _need(np.isfinite(patch).all(),'nonfinite model patch')
        # At near-native diagnostic spacing use linear sampling; explicitly not a
        # broad-coarsening filter or a physical-detail synthesis method.
        _need(step_km <= 1.5*min(native_steps), 'native downsampling ratio needs a qualified antialias transform')
        result=ndimage.map_coordinates(patch,[y-y0,x-x0],order=1,mode='nearest')
        geo={'kind':'Cearoi registered affine native array','source_shape':list(z.shape),
             'native_spacing_km_at_centre':list(native_steps), 'source_centre_yx':[cy,cx],
             'geometry_sha256':record['geometry_sha256'],
             'sampling':'linear diagnostic view at near-native spacing; no new detail'}

        inventory=record.get('class_inventory')
        _need(isinstance(inventory,dict),'saved class/protection inventory required')
        inventory_path=_checked_asset(inventory,cache)
        _need(inventory_path.stat().st_size < 64*2**20,'oversized class sample archive')
        prefix=inventory['prefix'];origin=np.asarray(inventory['origin_yx'],dtype=float)
        my=y-origin[0];mx=x-origin[1]
        sampled={}
        with np.load(inventory_path,allow_pickle=False) as data:
            for key in ('class','district','held','water'):
                values=data[prefix+key]
                _need(values.ndim==2 and values.size<=3_000_000,'invalid inventory raster')
                _need(my.min()>=0 and mx.min()>=0 and my.max()<=values.shape[0]-1
                      and mx.max()<=values.shape[1]-1,'inventory does not cover comparison window')
                sampled[key]=ndimage.map_coordinates(values.astype(np.float64),[my,mx],order=0,mode='nearest')
        eligible=((sampled['class']==record['expected_partition_class'])
                  & (sampled['district']==record['expected_district'])
                  & (sampled['held']==0) & (sampled['water']==0))
        # Match the actual metric core, not merely its named district or centre.
        coord=(np.arange(result.shape[0])+.5)*step_km
        core=((coord[:,None]>=collar_km)&(coord[:,None]<=size_km-collar_km)
              &(coord[None,:]>=collar_km)&(coord[None,:]<=size_km-collar_km))
        _need(core.sum()>=16 and eligible[core].all(),'comparison core includes wrong class or protected/water cells')
        geo['class_inventory']={'sha256':inventory['sha256'],'expected_partition_class':record['expected_partition_class'],
            'expected_district':record['expected_district'],'core_cells':int(core.sum()),
            'eligible_core_cells':int((eligible&core).sum()),'eligible_view_fraction':float(eligible.mean()),
            'held_view_fraction':float((sampled['held']!=0).mean()),
            'partition_counts':{str(int(k)):int(v) for k,v in zip(*np.unique(sampled['class'],return_counts=True))}}
    else:
        raise ValueError('COMPARISON HOLD: unknown raster format')
    _need(np.isfinite(result).all(),'nonfinite resampled view')
    distortion=np.cos(np.radians(latitude))/np.cos(np.radians(lat0))-1
    geo.update(centre_latlon=[lat0,lon0], support_km=[size_km,size_km],spacing_km=[step_km,step_km],
               sampled_centre_bounds=[float(longitude.min()),float(latitude.min()),float(longitude.max()),float(latitude.max())],
               local_east_scale_relative_error_min_max=[float(distortion.min()),float(distortion.max())])
    return result,geo



def source_grid(record, size_km, step_km, cache, collar_km=15.):
    if record['format'] != 'gdal_average_geotiff_zip':
        return _legacy_source_grid(record,size_km,step_km,cache,collar_km)
    return projected_source_grid(record,size_km,step_km,cache)



def _native_mosaic_average(path,declared,target,transform,shape,step_m):
    """Join bounded, same-CRS metric native samples before one average warp."""
    from contextlib import ExitStack
    import rasterio
    from rasterio.merge import merge
    from rasterio.enums import Resampling
    from rasterio.vrt import WarpedVRT
    from rasterio.warp import transform_bounds
    from rasterio.transform import array_bounds
    with ExitStack() as stack,rasterio.Env(GDAL_CACHEMAX=64*2**20,GTIFF_POINT_GEO_IGNORE='FALSE'):
        sources=[stack.enter_context(rasterio.open('/vsizip/'+path.as_posix()+'/'+r['member'])) for r in declared]
        first=sources[0]
        _need(first.crs.is_projected and first.crs.linear_units=='metre','native mosaic needs metric projected CRS')
        _need(all(d.crs==first.crs and d.res==first.res and d.transform.b==d.transform.d==0 for d in sources),
              'mixed native mosaic grids require separate qualification')
        bounds=transform_bounds(target,first.crs,*array_bounds(*shape,transform),densify_pts=41)
        pad=2*step_m+2*max(first.res)
        bounds=(bounds[0]-pad,bounds[1]-pad,bounds[2]+pad,bounds[3]+pad)
        estimate=(np.ceil((bounds[2]-bounds[0])/first.res[0])+2)*(np.ceil((bounds[3]-bounds[1])/first.res[1])+2)
        _need(estimate<=80_000_000,'native reference mosaic exceeds bounded support')
        native,affine=merge(sources,bounds=bounds,res=first.res,nodata=np.nan,dtype='float32',
                            resampling=Resampling.bilinear,method='first',target_aligned_pixels=True)
        # Rasterio merge can leave a rounded final edge unpopulated even when
        # source pixels exist. Remove only the surplus one-cell outer collar,
        # then PROVE that the actual requested footprint and averaging support
        # remain contained. Interior no-data is still a hard failure.
        from affine import Affine
        native=native[:,1:-1,1:-1]
        affine=affine*Affine.translation(1,1)
        actual=array_bounds(native.shape[1],native.shape[2],affine)
        required=transform_bounds(target,first.crs,*array_bounds(*shape,transform),densify_pts=41)
        _need(actual[0]<=required[0]-2*step_m and actual[1]<=required[1]-2*step_m
              and actual[2]>=required[2]+2*step_m and actual[3]>=required[3]+2*step_m,
              'rounded-edge exclusion would remove required averaging support')
        _need(np.isfinite(native).all(),'native mosaic has missing averaging support')
        with rasterio.io.MemoryFile() as mem:
            with mem.open(driver='GTiff',count=1,width=native.shape[2],height=native.shape[1],dtype='float32',
                          transform=affine,crs=first.crs,nodata=np.nan) as dst:
                dst.write(native)
            with mem.open() as src,WarpedVRT(src,crs=target.to_wkt(),transform=transform,height=shape[0],width=shape[1],
                                           resampling=Resampling.average,nodata=np.nan,dtype='float64',warp_mem_limit=64) as vrt:
                data=vrt.read(1,masked=True)
        valid=(~np.ma.getmaskarray(data))&np.isfinite(data.data)
        _need(valid.all(),'incomplete final mosaic view')
        meta=dict(native_mosaic_shape=list(native.shape[1:]),native_mosaic_transform=list(affine),
                  native_mosaic_crs=first.crs.to_string(),native_mosaic_complete_support=True,minimum_proven_collar_m=2*step_m,excluded_outer_native_pixels=1,
                  native_mosaic_sampling='first valid source; bilinear to common native-spacing grid, then GDAL average',
                  native_mosaic_overlap_qualified=False)
        return np.asarray(data.data),valid.astype(np.uint16),meta


def projected_source_grid(record,size_km,step_km,cache):
    """Explicit diagnostic average-warp, identical method for each donor.

    GDAL already translates Point registration into its corner transform.
    Do not add another half-pixel correction. First valid source wins at
    overlaps; disagreement is measured, not smoothed away or called passing.
    No terrain generation, bank qualification or vertical-datum conversion.
    """
    import rasterio
    from rasterio.vrt import WarpedVRT
    from rasterio.enums import Resampling
    from rasterio.transform import from_origin
    from pyproj import CRS, Transformer, Geod
    path=_checked_asset(record,cache)
    north,east=_grid(size_km,step_km); shape=north.shape
    lat0,lon0=map(float,record['centre_wgs84'])
    _need(-85<lat0<85 and -180<=lon0<=180,'bounded nonpolar Earth centre required')
    target=CRS.from_proj4(f'+proj=aeqd +lat_0={lat0} +lon_0={lon0} +datum=WGS84 +units=m +no_defs')
    transform=from_origin(-size_km*500,size_km*500,step_km*1000,step_km*1000)
    result=np.full(shape,np.nan,dtype=np.float64); counts=np.zeros(shape,np.uint16)
    samples=[]; differences=[]; declared=record['members']
    mosaic=record.get('mosaic_before_average',False)
    _need(type(mosaic) is bool,'mosaic option must be boolean')
    _need(1<=len(declared)<=128 and len({r['member'] for r in declared})==len(declared),'invalid member inventory')
    geod=Geod(ellps='WGS84')
    with zipfile.ZipFile(path) as archive,rasterio.Env(GDAL_CACHEMAX=64*2**20,GTIFF_POINT_GEO_IGNORE='FALSE'):
        names=archive.namelist()
        for row in declared:
            name=row['member'];_need(names.count(name)==1,'ambiguous source member')
            _need(archive.getinfo(name).file_size<=256*2**20,'oversized source member')
            raw=archive.read(name)
            _need(hashlib.sha256(raw).hexdigest()==row['sha256'],'changed member')
            with rasterio.io.MemoryFile(raw) as mem:
                with mem.open() as src:
                    _need(src.driver=='GTiff' and src.count==1 and src.crs is not None,'unsupported source raster')
                    _need(src.width*src.height<=20_000_000,'oversized native source')
                    registration=src.tags().get('AREA_OR_POINT')
                    _need(registration==row['registration'] and registration in ('Point','Area'),'registration mismatch')
                    _need(src.crs.to_string()==row['crs'],'source CRS mismatch')
                    to_geo=Transformer.from_crs(src.crs,4326,always_xy=True)
                    coords=[src.transform*(src.width/2+dx,src.height/2+dy) for dx,dy in ((0,0),(1,0),(0,1))]
                    ll=[to_geo.transform(x,y) for x,y in coords]
                    steps=[geod.inv(*ll[0],*point)[2] for point in ll[1:]]
                    _need(np.isfinite(steps).all() and min(steps)>0 and max(steps)<=step_km*1000,
                          'native grid cannot demonstrate requested finer detail')
                    if mosaic:
                        samples.append(dict(member=name,sha256=row['sha256'],crs=src.crs.to_string(),registration=registration,
                                            transform=list(src.transform),shape=list(src.shape),native_sample_steps_m=steps,nodata=src.nodata))
                        continue
                    with WarpedVRT(src,crs=target.to_wkt(),transform=transform,height=shape[0],width=shape[1],
                                   resampling=Resampling.average,nodata=np.nan,dtype='float64',warp_mem_limit=64) as vrt:
                        field=vrt.read(1,masked=True)
                    values=np.asarray(field.data);valid=(~np.ma.getmaskarray(field))&np.isfinite(values)
                    overlap=valid&(counts>0)
                    if overlap.any():differences.append(np.abs(values[overlap]-result[overlap]))
                    take=valid&(counts==0);result[take]=values[take];counts[valid]+=1
                    samples.append(dict(member=name,sha256=row['sha256'],crs=src.crs.to_string(),
                                        registration=registration,transform=list(src.transform),shape=list(src.shape),
                                        native_sample_steps_m=steps,nodata=src.nodata,covered_output_cells=int(valid.sum())))
    if mosaic:
        result,counts,mosaic_meta=_native_mosaic_average(path,declared,target,transform,shape,step_km*1000)
    _need((counts>0).all() and np.isfinite(result).all(),'uncovered or invalid comparison footprint')
    inv=Transformer.from_crs(target,4326,always_xy=True)
    lon,lat=inv.transform(east*1000,north*1000)
    _,_,dx=geod.inv(lon[:,:-1],lat[:,:-1],lon[:,1:],lat[:,1:])
    _,_,dy=geod.inv(lon[:-1,:],lat[:-1,:],lon[1:,:],lat[1:,:])
    overlap_values=np.concatenate(differences) if differences else np.zeros(1)
    geo=dict(kind='Earth diagnostic GDAL average-warp',centre_latlon=[lat0,lon0],support_km=[size_km,size_km],
             spacing_km=[step_km,step_km],target_crs_wkt=target.to_wkt(),target_transform=list(transform),
             sampled_centre_bounds=[float(lon.min()),float(lat.min()),float(lon.max()),float(lat.max())],
             actual_cardinal_steps_m=[float(min(dx.min(),dy.min())),float(max(dx.max(),dy.max()))],
             source_members=samples,overlap_cells=int((counts>1).sum()),
             overlap_disagreement_m=dict(max=float(overlap_values.max()),p95=float(np.percentile(overlap_values,95))),
             sampling='GDAL average; first valid member in frozen order; nodata excluded; no added Point offset',
             rasterio_version=rasterio.__version__,gdal_version=rasterio.__gdal_version__,
             native_vertical_datum=record.get('vertical_datum','UNKNOWN'),vertical_datum_verified_from_source=False,
             native_accuracy_qualified=False,source_spacing_is_not_native_accuracy=True,
             limitations=['Warped averages at source edges may have partial support; overlaps require review.',
                          'This average filter is not the legacy Gaussian sampler; only same-method comparisons are matched.'])
    if mosaic:
        geo.update(mosaic_meta)
        geo['sampling']=mosaic_meta['native_mosaic_sampling']
        geo['overlap_cells']=None
        geo['overlap_disagreement_m']=None
        geo['limitations']=['Native tile overlap consistency remains a separate source qualification.',
                           'Common native grid uses bilinear sampling; final average filter differs from legacy Gaussian.']
    return result,geo



def comparison_task(task_path, report_path, phase):
    """Execute actual saved-array measurements; no asserted metric dictionaries.

    Only discovery comparisons are admitted in this increment. A production
    bank cannot become qualified by relabelling these mixed discovery examples.
    """
    import cearoi_f5_metrics_v3 as F5V2
    task_path=Path(task_path).resolve(strict=True); report_path=Path(report_path)
    task=json.loads(task_path.read_text(encoding='utf-8'))
    _need(task.get('schema')=='earth-saved-comparison-v2','unsupported comparison task')
    _need(task.get('scope')=='discovery-readback-only','qualified shaping banks not implemented yet')
    _need(phase in ('before','after'),'unknown comparison phase')
    _need(not report_path.exists(),'comparison output must be fresh')
    rows=task['references']+([task['terrain'][phase]] if task['terrain'][phase] else [])
    _need(1 <= len(task['references']) <= 12,'bounded reference list required')
    _need(len({r['id'] for r in rows})==len(rows),'duplicate source identities')
    _need(len({(r['sha256'],r.get('member_sha256')) for r in task['references']})==len(task['references']),
          'duplicated reference bytes')
    cache={};records=[];tiles=[]
    step=float(task['spacing_km']);size=float(task['support_km'])
    for row in rows:
        z,geo=source_grid(row,size,step,cache,float(task['collar_km']))
        metrics=F5V2.physical_diagnostics(z,(step,step),float(task['collar_km']))
        records.append({'id':row['id'],'source':row,'geometry':geo,'metrics':metrics})
        if task.get('render'):
            tiles.append((row['id'],z,geo))
    code={str(p.resolve()):PROV.sha256(p) for p in [Path(__file__),*PROV.local_imports(Path(__file__))]}
    output={'schema':'earth-comparison-readback-v2','phase':phase,'scope':task['scope'],
            'task_sha256':PROV.sha256(task_path),'source_hashes':cache,'code_hashes':code,
            'records':records,'calculation_completed':True,'shaping_admitted':False,
            'status':'DISCOVERY_COMPARISON_ONLY_NOT_MORPHOLOGY_ACCEPTANCE',
            'limitations':['Mixed candidate subclasses, not 6–12 qualified examples per subclass.',
                          'DSM land cover, scientific imagery and geological qualification remain outstanding.',
                          'Raw D8 has unresolved flats and truncated boundary catchments.',
                          'Local metric frame distortion is reported; no global projection assumed.',
                          'No donor structures are yet consumed by the shaping calculation.']}
    report_path.parent.mkdir(parents=True,exist_ok=True)
    if tiles:
        # Large fixed-light small multiples; each has exact coordinates and scale.
        cell=460;header=130;cols=3;rows_n=(len(tiles)+cols-1)//cols
        canvas=Image.new('RGB',(cols*cell,header+rows_n*(cell+82)),(247,248,250))
        draw=ImageDraw.Draw(canvas)
        font=__import__('PIL.ImageFont',fromlist=['ImageFont']).truetype('C:/Windows/Fonts/arial.ttf',20)
        small=__import__('PIL.ImageFont',fromlist=['ImageFont']).truetype('C:/Windows/Fonts/arial.ttf',16)
        draw.text((20,15),f'Saved {phase} comparison — {size:g} km square / {step:g} km grid / fixed 2x light relief',font=font,fill='black')
        draw.text((20,48),'DISCOVERY ONLY: mixed landforms, unqualified DSM, cropped drainage; no morphology acceptance.',font=small,fill='black')
        draw.text((20,76),'Question: which structural differences persist on matched physical support? North up; scale bars 10 km.',font=small,fill='black')
        for i,(label,z,geo) in enumerate(tiles):
            left=(i%cols)*cell+10;top=header+(i//cols)*(cell+82)
            rgb=Image.fromarray(RD.render(z,step,exag=2.)).resize((cell-20,cell-20),Image.Resampling.NEAREST)
            canvas.paste(rgb,(left,top+66))
            draw.text((left,top),label,font=font,fill='black')
            lat,lon=geo['centre_latlon']
            draw.text((left,top+26),f'centre {lat:.4f}, {lon:.4f} | exact bounds in readback',font=small,fill='black')
            draw.text((left,top+46),f'{size:g} x {size:g} km; N up; {z.shape[0]} x {z.shape[1]} cells',font=small,fill='black')
            end=left+15+int((cell-20)*10/size);by=top+66+cell-35
            draw.line((left+15,by,end,by),fill='black',width=3)
        image_path=report_path.with_suffix('.png')
        _need(not image_path.exists(),'existing comparison image')
        canvas.save(image_path)
        output['comparison_image']={'path':str(image_path.resolve()),'sha256':PROV.sha256(image_path)}
    # Verify unchanged inputs after reading; no cached digest hides a mid-run edit.
    for name,digest in cache.items():
        _need(PROV.sha256(Path(name))==digest,'source changed during comparison')
    temp=report_path.with_suffix(report_path.suffix+'.tmp')
    _need(not temp.exists(),'interrupted write retained; use explicit recovery')
    with temp.open('x',encoding='utf-8') as f:
        json.dump(output,f,indent=2);f.flush();os.fsync(f.fileno())
    os.replace(temp,report_path)
    print(str(report_path),flush=True)
    return output


_legacy_main = main
def main():
    if '--comparison-task' not in sys.argv:
        return _legacy_main()
    ap=argparse.ArgumentParser()
    ap.add_argument('--comparison-task',required=True)
    ap.add_argument('--phase',choices=('before','after'),required=True)
    ap.add_argument('--report',required=True)
    a=ap.parse_args()
    comparison_task(a.comparison_task,a.report,a.phase)


if __name__ == "__main__":
    main()
