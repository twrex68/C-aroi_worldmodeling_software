"""Physical coordinates and drainage for two joined 50 m geographic strips."""
from pathlib import Path
import sys

import numpy as np
import rasterio

from world_model.evidence.cj30.reconcile import bounds, face, DEG_M, PREC
from world_model.safe_io import load_json

HERE = Path(__file__).resolve().parent
LEGACY = HERE.parent / 'le34'
sys.path.insert(0, str(LEGACY))
from edge_plan import gather

HELD = HERE.parent/'le34/audit_r1/out/VERIFIED.json'
NAME = 'east-variable-coast-v1-'


def frames(frame, overlap):
    original = bounds(frame)
    points = sorted({original['S'], original['N'], *(value for contact in overlap
                    for value in contact['intersection'][1::2])}, reverse=True)
    bands = []
    for north, south in zip(points, points[1:]):
        if north-south < PREC:
            continue
        row0 = round((original['N']-north)/frame['dlat_deg'])
        end = round((original['N']-south)/frame['dlat_deg'])
        assert end > row0
        active = [c for c in overlap if c['intersection'][1] < (north+south)/2 < c['intersection'][3]]
        west = max([original['W']]+[c['intersection'][2] for c in active])
        bands.append(dict(frame, H=end-row0, row0=row0, lat_n=north, lon_w=west,
                     dlat_deg=(north-south)/(end-row0),dlon_deg=(original['E']-west)/frame['W']))
    assert len(bands)==2 and sum(b['H'] for b in bands)==frame['H']
    return bands


def coordinates(bands):
    ys, xs = [], []
    for f in bands:
        ys.extend(f['lat_n']-(np.arange(f['H'])+.5)*f['dlat_deg'])
        xs.extend(np.broadcast_to(f['lon_w']+(np.arange(f['W'])+.5)*f['dlon_deg'],(f['H'],f['W'])))
    return np.asarray(ys),np.asarray(xs)


def receiving_west(store, old, contacts, bands):
    y, _ = coordinates(bands)
    slope_dy = max(b['dlat_deg'] for b in bands)
    options = [[] for lat in y]
    coasts = []
    for contact in contacts:
        row = old[contact['neighbour']]
        limits = contact['intersection']
        plan = load_json(store/row['construction'])
        coast = plan.get('coastal_terrain') or plan['source']['terrain']
        if coast not in coasts: coasts.append(coast)
        _, lat, lon, h = face(store/row['terrain'],'E')
        with np.load(store/row['receiver_and_restart']) as packet:
            field = 'terminal_in_coast' if 'terminal_in_coast' in packet else 'marine_destination_in_coast'
            targets = packet[field][:,-1]
        with rasterio.open(store/coast) as raster:
            assert (raster.read(2).ravel()[targets]==0).all()
        assert np.all(np.diff(lat)<0)
        dy = max(slope_dy,row['frame']['dlat_deg'])
        for i,latitude in enumerate(y):
            if not limits[1]-dy <= latitude <= limits[3]+dy: continue
            indices = np.flatnonzero(abs(lat-latitude)<=1.05*dy)
            options[i].extend((lat[j],lon[j],h[j],coasts.index(coast),int(targets[j])) for j in indices)
    west = np.array([max((v[2] for v in opts),default=np.nan)+.0031 for opts in options])
    return west,options,coasts


def trace(z, bands, source, oldf, options):
    """Evaluate D8 on the actual sample centres including the two sampling lattices."""
    y, x = coordinates(bands)
    h,w = z.shape
    with rasterio.open(source) as ds:
        orig = ds.read(1)
        stage = ds.read(2)
    ow = orig.shape[1]
    assert orig.shape[0]==h
    Z=np.column_stack((z,np.where(np.isfinite(orig),orig,stage)))
    Y=np.column_stack((np.broadcast_to(y[:,None],z.shape),
                       np.broadcast_to((oldf['lat_n']-(np.arange(h)+.5)*oldf['dlat_deg'])[:,None],orig.shape)))
    X=np.column_stack((x,np.broadcast_to(oldf['lon_w']+(np.arange(ow)+.5)*oldf['dlon_deg'],orig.shape)))
    active=np.column_stack((np.ones(z.shape,bool),np.isfinite(orig)))
    rows,cols = Z.shape
    ids=np.arange(Z.size,dtype=np.int32).reshape(Z.shape)
    links=ids.copy()
    best=np.zeros(Z.shape)
    for dy,dx in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
        a=np.s_[max(0,-dy):min(rows,rows-dy),max(0,-dx):min(cols,cols-dx)]
        b=np.s_[max(0,dy):min(rows,rows+dy),max(0,dx):min(cols,cols+dx)]
        distance=DEG_M*np.hypot(Y[a]-Y[b],(X[a]-X[b])*np.cos(np.radians((Y[a]+Y[b])/2)))
        slope=(Z[a]-Z[b])/distance
        use=active[a]&(slope>best[a])
        best[a][use]=slope[use]
        links[a][use]=ids[b][use]
    external=[]
    for i,candidates in enumerate(options):
        for lat,lon,height,index,terminal in candidates:
            assert z[i,0]>=height,'A pre-existing western donor can descend into the added raster'
            distance=DEG_M*np.hypot(y[i]-lat,(x[i,0]-lon)*np.cos(np.radians((y[i]+lat)/2)))
            slope=(z[i,0]-height)/distance
            if slope>best[i,0]:
                best[i,0]=slope;links[i,0]=Z.size+len(external);external.append((index+1,terminal))
    assert np.all(best[active]>0),('unintended dry sink',np.argwhere(active&(best<=0))[:5].tolist())
    assert np.all(links[:,w:]%cols>=w),'Original eastern donor changed'
    link=np.r_[links.ravel(),np.arange(Z.size,Z.size+len(external))]
    end=link.copy()
    for _ in range(len(end).bit_length()):end=end[end]
    ends=end[:Z.size].reshape(Z.shape)
    assert np.all(ends[:,w:]<Z.size)
    oldterm=(ends[:,w:]//cols)*ow+ends[:,w:]%cols-w
    local=ends[:,:w];west=local>=Z.size
    which=np.zeros(z.shape,np.int16);terminal=np.zeros(z.shape,np.int32)
    terminal[~west]=local[~west]//cols*ow+local[~west]%cols-w
    assert (stage.ravel()[terminal[~west]]==0).all()
    if west.any():
        choices=np.asarray(external,dtype=np.int32)[local[west]-Z.size]
        which[west],terminal[west]=choices.T
    return dict(receiver_in_join=links[:,:w],outlet_coast=which,terminal_in_coast=terminal,
                external_receivers=np.asarray(external,np.int32).reshape(-1,2)),oldterm
