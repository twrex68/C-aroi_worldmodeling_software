"""Read versioned LP geographic controls for the S3 binding worker after the gate."""
from collections import defaultdict
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

from cearoi_native_geom_v1 import NativeTransform
import cearoi_metric_v1 as metric


RF = 'v3_new_world/modeling/intermediates/rf1/'
SHAPE = (7572, 8192)
BP = 96
BBOX = [0, 0, *SHAPE]
OBL = 'ChatGPT/world_model/obligations/'
LEDGER = OBL + 'records/out/LEDGER.json'
PLAINS = OBL + 'records/out/D09_BLOCKS_r2.json'


def read(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


class Sources:
    def __init__(self, branch, data):
        self.branch, self.data = branch, data
        self.ids = {}

    def file(self, name, local=False, expected=None):
        path = (self.branch if local else self.data) / name
        if name not in self.ids:
            with path.open('rb') as stream:
                self.ids[name] = file_digest(stream, 'sha256').hexdigest()
        if expected and self.ids[name] != expected:
            raise ValueError('Source hash mismatch: ' + name)
        return path


def load_geography(s):
    ledger = read(s.file(LEDGER, local=True))
    def retained(key):
        source = ledger['inputs'][key]
        return s.file(source['path'], expected=source['sha256'])
    v9 = read(retained('districts_json'))
    if v9['block_px'] != BP:
        raise ValueError('Unexpected native block width')
    with np.load(retained('districts_npz'), allow_pickle=False) as z:
        owners, areas = z['instance'], z['area_blk_km2']
    with np.load(retained('partition'), allow_pickle=False) as z:
        classes, water_ids, ledger_land = z['cls'], z['lake_id'], z['land_final']
    assert classes.shape == water_ids.shape == ledger_land.shape == SHAPE
    dry = (classes >= 4) & (water_ids == 0)
    with np.load(s.file(RF+'fjord_districts_20261002_v1/fjord_districts.npz', expected='8e5e2e3a5721a8027445e8001c1f74bd37f4af9b7bf14a46a55d5e0e7da91736')) as z:
        fjord = z['lp'].astype(bool, copy=False)
    base = RF+'heights_v16_20260923_v12/'
    meta = read(s.file(base+'lp_elev_v16.json', expected='9dde16d04f8f458e9b3a048918a7443f88da5a0a5e40b0371d960e1dc8f9990e'))
    packed = np.load(s.file(base+'authored_floor_outline_native.npy', expected='32a8e71ac7c08de06ef7299be204384fac8624d8e8a924bb4c4ee2dd51231cee'))
    a,b,c,d = meta['window_yx']
    crop = np.unpackbits(packed, count=(c-a)*(d-b)).reshape(c-a,d-b)
    assert int(crop.sum()) == meta['area']['authored_region_px']
    rift = np.zeros(SHAPE, bool)
    rift[a:c,b:d] = crop
    return dict(ledger=ledger, v9=v9, owners=owners, areas=areas, ledger_land=ledger_land,
                dry=dry, classes=classes, fjord=fjord, rift=rift)


def lake_controls(s, rows):
    names = read(s.file(OBL+'CROSSWALK.json', local=True))['names']
    named = np.zeros(SHAPE, dtype=np.uint8)
    for i, name in enumerate(('CARRAND','WURAN','OSUL','SARAL'), 1):
        loc = names[name]['locator']
        y0,x0 = loc['origin_yx']
        with np.load(s.file(loc['path'], expected=loc['sha256'])) as z:
            y,x = z['cell_y'].astype(np.int32)+y0, z['cell_x'].astype(np.int32)+x0
        if named[y,x].any():
            raise ValueError('Overlapping named lake beds')
        named[y,x] = i
    loc = rows['OBL-R138-1-4']['locator']
    crop = np.load(s.file(loc['path']))
    y0,x0 = loc['origin_yx']
    raised = np.zeros(SHAPE, bool)
    raised[y0:y0+crop.shape[0],x0:x0+crop.shape[1]] = crop
    transform = NativeTransform.from_json(s.file(RF+'c1/refit_drymatched_20260918/lp/candidate_transform.json'))
    buffer = np.zeros(SHAPE, bool)
    # For an unrotated LP row, a great-circle disk around each source shore centre
    # intersects that row in an interval. Union those intervals with an integer sweep.
    water = named.astype(bool)
    sy,sx = np.nonzero(water & ~ndimage.binary_erosion(water, border_value=1))
    shore_lat,shore_lon = transform.latlon(sy, sx)
    latitude,lon = transform.latlon(np.arange(SHAPE[0]),0)
    lat2,lon2 = transform.latlon(np.arange(SHAPE[0]),1)
    dx = float(lon2[0]-lon[0])
    if not np.allclose(latitude,lat2,atol=1e-10,rtol=0) or not np.allclose(lon,lon[0]) or dx<=0:
        raise ValueError('Row-circle construction requires the unrotated LP registration')
    angle = 125*1.609344 / metric.RADIUS_KM
    order = np.argsort(shore_lat)
    p = np.radians(shore_lat[order])
    meridian = shore_lon[order]
    for y,lat in enumerate(np.radians(latitude)):
        i = np.searchsorted(p, lat-angle)
        j = np.searchsorted(p, lat+angle, side='right')
        if i == j:
            continue
        source = p[i:j]
        ratio = (np.cos(angle)-np.sin(source)*np.sin(lat)) / (np.cos(source)*np.cos(lat))
        width = np.degrees(np.arccos(np.clip(ratio,-1,1)))
        left = np.clip(np.ceil((meridian[i:j]-width-lon[0])/dx).astype(int),0,SHAPE[1])
        right = np.clip(1+np.floor((meridian[i:j]+width-lon[0])/dx).astype(int),0,SHAPE[1])
        delta = np.bincount(left,minlength=SHAPE[1]+1) - np.bincount(right,minlength=SHAPE[1]+1)
        buffer[y] = np.cumsum(delta[:-1])>0
    return named, raised, buffer


def islands(s, dry):
    inventory = read(s.file(RF+'island_inventory_20261001_v3/inventory.json'))
    gaz = {r['id']:r for r in read(s.file(RF+'island_gazetteer_authored_v4.json'))['islands']}
    labels = np.zeros(SHAPE, np.uint16)
    table = {}
    arc_members = {'LP-ISL-003','LP-ISL-004','LP-ISL-017','LP-ISL-032','LP-ISL-097'}
    for row in (r for r in inventory['islands'] if r['sheet']=='lp'):
        y0,x0,y1,x1 = row['bbox_yxyx']
        ys,xs = max(y0-1,0),max(x0-1,0)
        region = np.s_[ys:y1+1,xs:x1+1]
        stamp,_ = ndimage.label(dry[region],structure=np.ones((3,3),bool))
        limits = (slice(y0-ys,y1-ys),slice(x0-xs,x1-xs))
        matches = [k for k,bb in enumerate(ndimage.find_objects(stamp),1) if bb==limits and np.count_nonzero(stamp[bb]==k)==row['px']]
        if len(matches)!=1:
            raise ValueError(f"Island native footprint differs for {row['body']}")
        selected = stamp==matches[0]
        assert not labels[region][selected].any()
        labels[region][selected] = row['body']
        ident = row.get('gazetteer_id')
        fixed = gaz.get(ident,{})
        lat = abs(row['lat'])
        band = 'tropical' if lat<23.5 else 'temperate' if lat<55 else 'subpolar/polar'
        feature = fixed.get('special_geology') or row.get('authored_exception')
        formation = 'volcanic arc' if ident in arc_members else None
        ruling = ('OBL-R44-2' if ident=='LP-ISL-097' else 'OBL-R42-2') if formation else None
        table[row['body']] = dict(id=ident, name=row.get('name') or fixed.get('name'), size_bin=row['size_bin'],
            terrain_size={'massive':'huge','islet':'small'}.get(row['size_bin'],row['size_bin']),
            latitude=row['lat'], climatic_band_proposal=band, formation=formation,
            formation_ruling=ruling, authored_feature=feature,
            chain=fixed.get('chain'), group='Isles of Fain' if ident=='LP-ISL-097' else (fixed.get('group') or row.get('group')),
            native_cells=row['px'], relief_inventory=row.get('feature_category'))
    assert len(table)==len([r for r in inventory['islands'] if r['sheet']=='lp'])
    return labels,table
