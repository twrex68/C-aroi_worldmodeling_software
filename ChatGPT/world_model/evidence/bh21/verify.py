"""Read raw LAS X/Y independently, remeasure the saved profile, and compare dry footprints."""
import hashlib
import io
import json
from collections import Counter

import numpy as np
import rasterio
from pyproj import CRS, Transformer
from rasterio.windows import Window
from scipy.spatial import cKDTree

from acquire import ROUND, LAND, outdir, save
from support import DEM_OUT, pdal

M = ROUND / 'measure_r2/out'
P = ROUND / 'support_r2/out'
load = lambda p: json.loads(p.read_text(encoding='utf8'))


def verify(out):
    header = load(M/'POINT_HEADER.json')
    line = load(M/'PROFILE.json')
    summary = load(M/'SUMMARY.json')
    # Recheck custody of every retained download and the pre-existing land DEM.
    checked = []
    for source in [DEM_OUT, ROUND/'support_r1/out', P]:
        for receipt in load(source/'RECEIPTS.json'):
            with (source/receipt['name']).open('rb') as f:
                assert hashlib.file_digest(f,'sha256').hexdigest() == receipt['sha256']
            checked.append(receipt['name'])
    lr = load(LAND.with_suffix('.READBACK.json'))
    with LAND.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest() == lr['grid_sha256']
    assert 'NAVD 88' in lr['source_files'][0]['catalogue_attributes']['VerticalDatum']
    assert 'NAVD88' in (DEM_OUT/'dem.xml').read_text('utf-8-sig')
    assert '10 meters' in (DEM_OUT/'dem.xml').read_text('utf-8-sig')

    with rasterio.open(DEM_OUT/'rielg_dtm.tif') as dem, rasterio.open(LAND) as land:
        horizontal = CRS.from_wkt(header['srs']['horizontal'])
        conv = Transformer.from_crs(horizontal, dem.crs, always_xy=True)
        # Limit raw decoding to a strip enclosing all profile stations and their nearest points.
        xy = np.array([s['xy'] for s in line])
        raw = Transformer.from_crs(dem.crs, horizontal, always_xy=True).transform(*xy.T)
        a,b=np.min(raw,axis=1)-8
        c,d=np.max(raw,axis=1)+8
        pipeline = [dict(type='readers.las',filename=str(P/'sample.copc.laz')),
                    dict(type='filters.crop',bounds=f'([{a},{c}],[{b},{d}])'),
                    dict(type='filters.expression',expression='Classification == 2 || Classification == 40'),
                    dict(type='writers.text',filename='STDOUT',order='X,Y,Classification',keep_unspecified=False,precision=6)]
        points = np.loadtxt(io.BytesIO(pdal(['pipeline','--stdin'],input=json.dumps(pipeline).encode())),
                            delimiter=',',skiprows=1,ndmin=2)
        px,py = conv.transform(points[:,0],points[:,1])
        rc,cc = rasterio.transform.rowcol(dem.transform,px,py)
        checks = {}
        for code,role in [(2,'ground'),(40,'bed')]:
            mask = points[:,2]==code
            assert mask.any()
            tree = cKDTree(np.column_stack((px[mask],py[mask])))
            ds,_=tree.query(xy)
            counts = Counter(zip(rc[mask],cc[mask]))
            occupied = []
            for j,s in enumerate(line):
                row,col=dem.index(*s['xy'])
                assert s[role+'_count'] == counts[row,col], (role,s['m'],counts[row,col])
                if counts[row,col]:
                    occupied.append(s['m'])
            side = (np.array([s['m'] for s in line])<=0) if code==2 else (np.array([s['m'] for s in line])>=0)
            side[[0,-1]]=False
            checks[role]=dict(raw_points_in_strip=int(mask.sum()),directly_occupied_chainages=occupied,
                              furthest_nearest_point_m=float(ds[side].max()),nearest_to_origin_m=float(ds[line.index(summary['transition'])]))
        for s in line:
            z=next(dem.sample([s['xy']],masked=True))[0]
            assert (np.ma.is_masked(z) and s['z_m'] is None) or float(z)==s['z_m']
        assert line[0]['z_m'] is None and line[-1]['z_m'] is None
        assert all(s['z_m'] is not None for s in line[1:-1])
        # Compare all fully supported 25 m cells in the chosen tile to put the on-line pair in context.
        with rasterio.open(M/'class2.tif') as ground, rasterio.open(M/'class40.tif') as bed:
            window=Window(*[summary['window_rc'][1], summary['window_rc'][0],ground.width,ground.height])
            z=dem.read(1,window=window,masked=True).filled(np.nan)
            g=ground.read(1)>0
            w=bed.read(1)>0
            rows,cols=np.indices(z.shape)
            # Nearest occupied pixel center within two metres, via explicit lattice offsets.
            cover = np.zeros_like(g)
            pad = np.pad(g,2)
            for u in range(-2,3):
                for v in range(-2,3):
                    if u*u+v*v<=4:
                        cover |= pad[2+u:2+u+g.shape[0],2+v:2+v+g.shape[1]]
            x,y=ground.transform*(cols+.5,rows+.5)
            to_land = Transformer.from_crs(dem.crs,land.crs,always_xy=True)
            lx,ly=to_land.transform(x,y)
            col,row=(~land.transform)*(lx,ly)
            ids=np.floor(row).astype(int)*land.width+np.floor(col).astype(int)
            keys,inv=np.unique(ids.ravel(),return_inverse=True)
            ns=np.bincount(inv)
            ok=np.isfinite(z)&cover&~w
            candidates=np.flatnonzero((ns==625)&(np.bincount(inv,weights=ok.ravel())==625))
            cells=[]
            for idx in candidates:
                r,c = map(int,divmod(keys[idx],land.width))
                lv = land.read(1,window=Window(c,r,1,1),masked=True)[0,0]
                if np.ma.is_masked(lv):
                    continue
                val=float(z[ids==keys[idx]].mean(dtype='float64'))
                cells.append(dict(rc=[r,c],usgs=float(lv),noaa=val,dz=val-float(lv)))
            matched=load(M/'LAND_CELLS.json')
            for cell in matched:
                same=next((p for p in cells if p['rc']==cell['land_rc']),None)
                assert cell['eligible']==(same is not None)
                if same:
                    assert same['dz']==cell['difference_m']
            dz=np.array([p['dz'] for p in cells])
            save(out/'TILE_LAND.json', cells)
            tile_stats=dict(n=len(cells), p05_median_p95_m=np.percentile(dz,[5,50,95]).tolist(),
                            minmax_m=[float(dz.min()),float(dz.max())],median_absolute_m=float(np.median(np.abs(dz))))
            transform_note=to_land.get_last_used_operation().description
        # Bind the result to the actual island outlet record, without moving any author control.
        route=load(ROUND.parent/'sh21/check_r3/out/ROUTES.json')['results']['Kunis']
        save(out/'VERIFY.json',dict(verified=True,source_hashes_checked=checked+[LAND.name],verified_line_stations=len(line),
             raw_support=checks,tile_land=tile_stats,land_transform=transform_note,
             point_transform=conv.description,point_pipeline=conv.definition,kunis_witness=route['witness'],
             noaa_minus_usgs=True,approval_scope='One Earth reference for the approach to the Corprey receiving cell.'))


if __name__ == '__main__':
    verify(outdir())
