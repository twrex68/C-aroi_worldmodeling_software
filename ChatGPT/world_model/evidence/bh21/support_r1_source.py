"""Choose one affordable tile with a shore transition, then retain its classified points."""
import os
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.windows import from_bounds

from acquire import HOST, LAND, ROUND, fetch, outdir, save

DEM_OUT = ROUND / 'acquire_r2/out'
CLOUD = HOST + 'laz/geoid18/8525/'
PDAL_BIN = Path('C:/Program Files/ArcGIS/Pro/bin/Python/envs/arcgispro-py3/Library/bin')


def pdal(args, **kwargs):
    env = os.environ.copy()
    env.update(PATH=str(PDAL_BIN) + os.pathsep + str(PDAL_BIN.parents[4]) + os.pathsep + env['PATH'],
               PROJ_DATA=str(PDAL_BIN.parent / 'share/proj'), GDAL_DATA=str(PDAL_BIN.parent / 'share/gdal'))
    args = [str(PDAL_BIN / 'pdal.exe'), *args]
    result = subprocess.run(args, capture_output=True, env=env, timeout=40, **kwargs)
    if result.returncode:
        raise RuntimeError(f'{result.returncode}: {result.stderr[-2000:]!r}')
    return result.stdout


if __name__ == '__main__':
    out = outdir()
    receipts = []
    for remote, name in [('metadata_me2017_blue_hill_bay_riegl.xml', 'point_metadata.xml'),
                         ('minmax_me2017_blue_hill_bay_riegl_m8525.csv', 'minmax.csv')]:
        receipts.append(fetch(CLOUD + remote, out / name, 200000))
    save(out / 'RECEIPTS.json', receipts)
    (out / 'PDAL.txt').write_bytes(pdal(['--version']))
    listing = ET.parse(DEM_OUT / 'tiles.xml')
    import csv
    rows = list(csv.DictReader((out / 'minmax.csv').read_text('utf-8-sig').splitlines()))
    save(out / 'CATALOG_FIELDS.json', rows[:1])
    tiles = []
    with rasterio.open(DEM_OUT / 'rielg_dtm.tif') as dem, rasterio.open(LAND) as land:
        for entry in listing.findall('{*}Contents'):
            key = entry.findtext('{*}Key')
            size = int(entry.findtext('{*}Size'))
            match = re.search(r'_tile_(\d+)_(\d+)_classified.copc.laz$', key)
            if not match or not 100000 < size <= 20000000:
                continue
            x, y = map(int, match.groups())
            # In the NOAA tile names, coordinates index a 500 m UTM tile.
            # Select using the observed point bounds below when available.
            item = next((r for r in rows if match[1]+'_'+match[2] in ' '.join(r.values())
                         and key.split('/')[-1][:8] in ' '.join(r.values())), None)
            if not item:
                continue
            fields = {k.lower().strip().replace('_',''):v for k,v in item.items()}
            if {'minx','miny','maxx','maxy'} <= fields.keys():
                bounds = [float(fields[k]) for k in ('minx','miny','maxx','maxy')]
                if abs(bounds[0]) < 180:
                    transform = Transformer.from_crs(4269, dem.crs, always_xy=True)
                    bounds = transform.transform_bounds(*bounds)
            else:
                bounds = [x,y,x+500,y+500]
            l,b,r,t = bounds
            if r-l < 60 or t-b < 60:
                continue
            if not (land.bounds.left+15 < l < r < land.bounds.right-15 and land.bounds.bottom+15 < b < t < land.bounds.top-15):
                continue
            z = dem.read(1, window=from_bounds(*bounds, dem.transform), boundless=True,
                         out_shape=(max(1,round((t-b)/5)),max(1,round((r-l)/5))), masked=True).filled(np.nan)
            # Rank by the smaller area of substantial positive and negative relief.
            # Signs nominate a tile only. Point classifications establish roles.
            high, low = int((z > 2).sum()), int((z < -2).sum())
            tiles.append(dict(key=key,bytes=size,bounds=bounds,above=high,below=low,score=min(high,low)))
    tiles.sort(key=lambda t:(-t['score'],t['bytes'],t['key']))
    save(out / 'SELECTION.json', dict(tiles=tiles, selected=tiles[0]))
    best = tiles[0]
    assert best['score'] > 0
    receipts.append(fetch(HOST + best['key'], out / 'sample.copc.laz', best['bytes']))
    assert receipts[-1]['bytes'] == best['bytes']
    save(out / 'RECEIPTS.json', receipts)
