"""Check each missing station on the original Blue Hill Bay one-metre lattice."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

import numpy as np
from pyproj import CRS
from scipy.spatial import cKDTree

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / 'bh21'))
from acquire import HOST, fetch, outdir, save
from support import pdal

CLOUD = HOST + 'laz/geoid18/8526/'
TILE = '20170705_tile_535000_4905000.copc.laz'


def main(out):
    catalog = 'minmax_me2017_blue_hill_bay_shoals_m8526.csv'
    receipts = [fetch(CLOUD + catalog, out / 'bounds.csv', 25000)]
    save(out / 'RECEIPTS.json', receipts)
    old = D.parent / 'sc21/support_r1/out/SUPPORT.json'
    inventory = json.loads((D.parent/'sc21/checkpoint/RETENTION.json').read_text())['files']
    assert hashlib.sha256(old.read_bytes()).hexdigest() == next(v['sha256'] for v in inventory if v['path'].endswith('support_r1/out/SUPPORT.json'))
    control = json.loads(old.read_text())
    dy, dx = control['axis_rc_per_m']
    x0, y0 = control['survey_origin_xy']
    stations = np.arange(117, 137)
    xy = np.column_stack((x0+stations*dx, y0-stations*dy))
    xmin, ymin = xy.min(axis=0)-4
    xmax, ymax = xy.max(axis=0)+4
    matches=[]
    with (out/'bounds.csv').open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f,skipinitialspace=True):
            def number(name):
                return float(row[name].replace('np.float64(', '').strip('() '))
            if number('min_x')<=xmax and number('max_x')>=xmin and number('min_y')<=ymax and number('max_y')>=ymin:
                matches.append(row['Filename'])
    assert matches==[TILE], matches
    cloud = out / TILE
    receipts.append(fetch(CLOUD + TILE, cloud, 1182376))
    assert receipts[-1]['bytes']==1182376
    save(out / 'RECEIPTS.json', receipts)
    meta=json.loads(pdal(['info','--metadata',str(cloud)]))['metadata']
    crs=CRS.from_wkt(meta['srs']['wkt'])
    assert crs.sub_crs_list[0].to_epsg()==6348
    pipeline=[dict(type='readers.las',filename=str(cloud)),
              dict(type='filters.expression',expression='Classification == 40 && Withheld == 0'),
              dict(type='writers.text',filename='STDOUT',order='X,Y,Z',keep_unspecified=False,precision=6)]
    data=np.loadtxt(io.BytesIO(pdal(['pipeline','--stdin'],input=json.dumps(pipeline).encode())),delimiter=',',skiprows=1,ndmin=2)
    assert data.shape[1]==3 and np.isfinite(data).all()
    bins,counts=np.unique(np.floor(data[:,:2]).astype(int),axis=0,return_counts=True)
    count_by_bin=dict(zip(map(tuple,bins),counts))
    station_bins=np.floor(xy).astype(int)
    nearest,idx=cKDTree(data[:,:2]).query(xy)
    bin_dist,bin_idx=cKDTree(bins).query(station_bins)
    records=[]
    for i,s in enumerate(stations):
        direct=int(count_by_bin.get(tuple(station_bins[i]),0))
        records.append(dict(station_m=int(s),xy=xy[i].tolist(),bin_xy=station_bins[i].tolist(),
            direct_returns=direct,nearest_raw_m=float(nearest[i]),nearest_return_xyz=data[idx[i]].tolist(),
            nearest_bin_distance_m=float(bin_dist[i]),nearest_bin_xy=bins[bin_idx[i]].tolist(),
            bed_supported=bool(bin_dist[i]<=2)))
    save(out/'STATIONS.json',dict(stations=records,all_supported=bool(np.all(bin_dist<=2)),
        station_rule='A nonwithheld class 40 point occupies a 1 m bin within 2 bin-center metres of the station bin.',
        source_tile=TILE,matching_catalogue_tiles=matches,total_tile_points=meta['count'],
        nonwithheld_class40=len(data),crs=crs.to_wkt(),point_vertical='NAVD88 GEOID18',raw_points_used_for_height_tie=False))


if __name__=='__main__':
    main(outdir())
