"""Independent nearest-control and saved shelf-profile readback."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from approach import HERE, FM, archived, geom, inventoried, metric, output, save, sources, tiles
from mouth import read


def independent_distance(frame, native, land, bed, origin, seed, info):
    # Make every qualifying center a terminal in a directed graph. A second
    # terminal measures the minimum cost of reaching a search boundary.
    low, high = np.asarray(info['box_yx'])
    window = native[low[0]:high[0], low[1]:high[1]]
    local = np.column_stack(np.where(window == 0))
    pos = local + low
    lookup = np.full(window.shape, -1, dtype=int)
    lookup[tuple(local.T)] = np.arange(len(pos))
    la, lo = frame.latlon(*pos.T)
    u, v, w = [], [], []
    for offset in ((1,0),(-1,0),(0,1),(0,-1)):
        other = local + offset
        ids = np.flatnonzero(np.all((other>=0) & (other<window.shape), axis=1))
        dest = lookup[tuple(other[ids].T)]
        good = dest >= 0
        a,b = ids[good],dest[good]
        u.extend([a]); v.extend([b]); w.extend([metric.gc_km(la[a],lo[a],la[b],lo[b])])
    lat,lon = metric.world_latlon(bed.shape)
    r,c = np.where((bed < -8) & np.isfinite(bed) & ~land)
    py,px = frame.inverse(lat[r],lon[c])
    yy,xx = np.floor(np.array([py,px])+.5).astype(int)
    inside = (yy>=low[0]) & (xx>=low[1]) & (yy<high[0]) & (xx<high[1])
    ii = np.flatnonzero(inside)
    ii = ii[native[yy[ii],xx[ii]] == 0]
    nodes = lookup[yy[ii]-low[0],xx[ii]-low[1]]
    n = len(pos)
    # Give each center its own terminal; no merging or summing last links.
    u.append(nodes); v.append(n+np.arange(len(ii)))
    w.append(metric.gc_km(la[nodes], lo[nodes], lat[r[ii]], lon[c[ii]]))
    edge = np.flatnonzero(np.any(((pos==low) & (low>0)) | ((pos==high-1) & (high<native.shape)), axis=1))
    end = n + len(ii)
    u.append(edge); v.append(np.full(len(edge),end)); w.append(np.zeros(len(edge)))
    graph = coo_matrix((np.concatenate(w),(np.concatenate(u),np.concatenate(v))),
                       shape=(end+1,end+1)).tocsr()
    distances = dijkstra(graph, indices=lookup[tuple(seed-low)], directed=True)
    j = np.argmin(distances[n:end])
    i = ii[j]
    assert [r[i],c[i]] == info['world_rc']
    first = float(metric.gc_km(*frame.latlon(*origin),*frame.latlon(*seed)))
    assert abs(distances[n+j]+first-info['shortest_km']) < 1e-7
    assert distances[-1] > distances[n+j]
    return float(distances[n+j]+first)


def spans(stations, mask):
    changes = np.flatnonzero(np.diff(np.r_[False,mask,False]))
    return [[float(stations[a]/1000),float(stations[b-1]/1000)] for a,b in changes.reshape(-1,2)]


def run(out):
    with np.load(sources()['partition']) as z:
        native = z['cls']
    frame = geom.sheet_geom('lp', *native.shape)
    land,bed = archived()
    lat,lon = metric.world_latlon(bed.shape)
    build = HERE / 'build_r1/out'
    results = {}
    for body, modes in read(build/'APPROACH.json').items():
        folder = FM / ('build_r4/out' if body=='1' else 'check_r8/out/export')
        records = inventoried(FM, (folder.relative_to(FM)/'TILES.json').as_posix())['records']
        old = inventoried(FM, ('build_r2/out' if body=='1' else 'build_r5/out/receiver')+'/SHELF.json')
        summary = {}
        for mode, row in modes.items():
            tile = row['tile']
            f,meta = tiles.read_tile(build/tile['file'])
            assert tiles.verify_committed(build,tile,sorted(f)) == (True,'ok')
            s,p = f['station_m'],f['native_yx']
            vert = f['vertices_yx']
            la,lo = frame.latlon(*vert.T)
            seg = metric.gc_km(la[:-1],lo[:-1],la[1:],lo[1:])*1000
            chain = np.r_[0,np.cumsum(seg)]
            np.testing.assert_allclose(chain,f['vertex_distance_m'],atol=1e-7,rtol=0)
            regular = np.arange(0,chain[-1],250.)
            assert np.isin(regular,s).all() and np.all(np.diff(s)>0) and np.max(np.diff(s))<=250.
            np.testing.assert_allclose(np.column_stack([np.interp(s,chain,k) for k in vert.T]),p,rtol=0,atol=1e-8)
            vcell = np.floor(vert[1:]+.5).astype(int)
            assert np.all(np.abs(np.diff(vcell,axis=0)).sum(axis=1)<=1)
            assert (native[tuple(vcell.T)]==0).all() and np.all(f['stage_m']==0)
            assert np.array_equal(p[0],old['face_yx'])
            r,c = meta['world_rc']
            assert bed[r,c]<-8 and not land[r,c]
            np.testing.assert_allclose(frame.latlon(*p[-1]),[lat[r],lon[c]],rtol=0,atol=1e-9)
            known = np.flatnonzero(np.isfinite(f['fixed_bed_m']))
            targets = [-170,bed[r,c]]
            origin = p[0]
            seed = np.array(old['start_yx'])
            if mode=='via_floor':
                origin = np.array(old['endpoint_native_yx'])
                seed = np.floor(origin+.5).astype(int)
                targets.insert(1, bed[tuple(old['endpoint_world_rc'])])
                assert targets[1]==-8 and np.array_equal(p[known[1]],origin)
                np.testing.assert_array_equal(vert[:len(old['route_yx'])],old['route_yx'])
            assert known[0]==0 and known[-1]==len(s)-1
            np.testing.assert_array_equal(f['fixed_bed_m'][known], targets)
            np.testing.assert_array_equal(f['diagnostic_bed_m'][known], targets)
            certified = independent_distance(frame,native,land,bed,origin,seed,row['search'])
            # Reopen the original georeferenced 250 m grids at both extents.
            for rec in records:
                orig,geo = tiles.read_tile(folder/rec['file'])
                assert tiles.verify_committed(folder,rec,sorted(orig))==(True,'ok')
                xy = (p[0]-geo['chart_center_yx']) @ np.array(geo['native_to_along_across_m'])
                h = orig['bed_250']
                y,x = np.floor(xy[::-1]/250+(len(h)-1)/2).astype(int)
                patch = h[y:y+2,x:x+2]
                assert np.isfinite(patch).any() and np.all(patch[np.isfinite(patch)]==-170)
                assert np.all(orig['stage_250'][y:y+2,x:x+2]==0)
            # Bracket each station using ascending axes, independently of producer indexing.
            la,lo = frame.latlon(*p.T)
            rr = np.clip(len(lat)-np.searchsorted(lat[::-1],la,side='left')-1,0,len(lat)-2)
            cc = np.searchsorted(lon,lo,side='right')-1
            donors = np.stack([bed[rr+a,(cc+b)%len(lon)] for a,b in ((0,0),(0,1),(1,0),(1,1))])
            wet = np.stack([~land[rr+a,(cc+b)%len(lon)] for a,b in ((0,0),(0,1),(1,0),(1,1))]).all(axis=0)
            # At exact centers either bracketing convention may choose the neighbor
            # on the other side. Control identity is checked directly there.
            nondeg = (np.min(abs(lat[:,None]-la),axis=0)>1e-8) & (np.min(abs(lon[:,None]-lo),axis=0)>1e-8)
            np.testing.assert_array_equal(wet[nondeg],f['four_wet'][nondeg])
            deep = wet & np.all(donors < -8,axis=0)
            np.testing.assert_array_equal(deep[nondeg],f['four_deeper'][nondeg])
            dy = (la-lat[rr])/(lat[rr+1]-lat[rr])
            dx = (lo-lon[cc])/(lon[1]-lon[0])
            expected = (1-dy)*((1-dx)*donors[0]+dx*donors[1])+dy*((1-dx)*donors[2]+dx*donors[3])
            use = nondeg & wet
            np.testing.assert_allclose(f['regional_bilinear_m'][use],expected[use],rtol=0,atol=1e-7)
            # Report intervals between consecutive regular samples. Do not count
            # an archived point as an areal reach by itself.
            regional = f['regional_bilinear_m']
            interior = np.isin(s,regular) & (s>0) & ~np.isin(np.arange(len(s)),known)
            summary[mode] = dict(verified=True,certified_search_km=certified,
                fixed_station_km=(s[known]/1000).tolist(), fixed_bed_m=targets[:1]+[float(a) for a in targets[1:]],
                unqualified_native_stations=int(len(s)-len(known)),
                sampled_regional_wet_km=spans(s,interior & np.isfinite(regional)),
                sampled_regional_below_floor_km=spans(s,interior & (regional < -8-1e-7)),
                sampled_all_four_deeper_km=spans(s,interior & f['four_deeper']),
                exact_stage_m=0,exact_sill_m=-170,matched_mouth_extents_km=[16,24])
        results[body] = summary
    save(out/'READBACK.json',results)


if __name__=='__main__':
    run(output())
