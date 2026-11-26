"""Find the first deeper v7 control by wet-route distance and sample each R13 approach."""
from pathlib import Path
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

HERE = Path(__file__).resolve().parent
FM = HERE.parent / 'fm22'
sys.path.insert(0, str(FM))
from mouth import RF, checked, geom, inventoried, metric, output, save, sources, tiles


def archived():
    path = checked(RF / 'bathymetry_20260922_v7/bathymetry_v7.npz',
                   '1bd47102a29cfd85fbf81b8d345bcf9120c09a3f26012fcde51047d7f4b9386c')
    with np.load(path) as z:
        return z['land'], z['z_bed']


def length(frame, a, b):
    return 1000 * metric.gc_km(*frame.latlon(*np.asarray(a).T), *frame.latlon(*np.asarray(b).T))


def centers(frame, native, land, bed):
    lat, lon = metric.world_latlon(land.shape)
    rr, cc = np.where(~land & np.isfinite(bed) & (bed < -8))
    y, x = frame.inverse(lat[rr], lon[cc])
    p = np.column_stack((y, x))
    cells = np.floor(p + .5).astype(int)
    inside = np.all((cells >= 0) & (cells < native.shape), axis=1)
    keep = np.flatnonzero(inside)
    keep = keep[native[tuple(cells[keep].T)] == 0]
    return np.column_stack((rr[keep], cc[keep])), p[keep], cells[keep]


def find_first(frame, native, seed, face, catalog):
    rc, points, cells = catalog
    # An unsettled route outside the box costs at least its first wet boundary
    # visit. Expand until even that lower bound exceeds the winning distance.
    for factor in (1, 2, 4):
        pad = np.array([130, 520]) * factor
        lo = np.maximum(0, seed - pad)
        hi = np.minimum(native.shape, seed + pad + 1)
        wet = native[lo[0]:hi[0], lo[1]:hi[1]] == 0
        iy, ix = np.where(wet)
        mapped = np.full(wet.shape, -1, dtype=int)
        mapped[iy, ix] = np.arange(len(iy))
        pos = np.column_stack((iy, ix)) + lo
        lat, lon = frame.latlon(*pos.T)
        u, v = [], []
        for a, b in ((mapped[:-1], mapped[1:]), (mapped[:, :-1], mapped[:, 1:])):
            use = (a >= 0) & (b >= 0)
            u.append(a[use])
            v.append(b[use])
        u, v = np.concatenate(u), np.concatenate(v)
        weights = 1000 * metric.gc_km(lat[u], lon[u], lat[v], lon[v])
        graph = coo_matrix((weights, (u, v)), shape=(len(pos), len(pos))).tocsr()
        distances, pred = dijkstra(graph, directed=False, indices=mapped[tuple(seed-lo)],
                                   return_predecessors=True)
        ix_c = np.flatnonzero(np.all((cells >= lo) & (cells < hi), axis=1))
        if not ix_c.size:
            continue
        ids = mapped[tuple((cells[ix_c] - lo).T)]
        costs = distances[ids] + length(frame, cells[ix_c], points[ix_c])
        winner = int(np.argmin(costs))
        bound = np.any(((pos == lo) & (lo > 0)) | ((pos == hi-1) & (hi < native.shape)), axis=1)
        escape = float(np.min(distances[bound], initial=np.inf))
        if not np.isfinite(costs[winner]) or costs[winner] >= escape:
            continue
        idx = ix_c[winner]
        path = [int(ids[winner])]
        while pred[path[-1]] >= 0:
            path.append(int(pred[path[-1]]))
        vertices = np.vstack((face, pos[path[::-1]], points[idx]))
        first_link = float(length(frame, face, seed))
        cert = dict(world_rc=rc[idx].tolist(), centers_in_box=len(ids),
                    lower_bound_to_leave_box_km=None if np.isinf(escape) else (escape+first_link)/1000,
                    shortest_km=(costs[winner]+first_link)/1000,
                    box_yx=[lo.tolist(), hi.tolist()])
        return vertices, cert
    raise ValueError('No certified first control in bounded search')


def build(out):
    land, bed = archived()
    with np.load(sources()['partition']) as z:
        native = z['cls']
    frame = geom.sheet_geom('lp', *native.shape)
    catalog = centers(frame, native, land, bed)
    lat, lon = metric.world_latlon(bed.shape)
    result = {}
    for body, prefix in ((1,'build_r2/out'), (2,'build_r5/out/receiver')):
        old = inventoried(FM, prefix + '/SHELF.json')
        seed, face = np.array(old['start_yx']), np.array(old['face_yx'])
        direct, first = find_first(frame, native, seed, face, catalog)
        old_end = np.array(old['endpoint_native_yx'])
        onward, next_control = find_first(frame, native, np.floor(old_end+.5).astype(int), old_end, catalog)
        # Preserve the original fixed shallow control on the second test path.
        continued = np.vstack((old['route_yx'], onward[1:]))
        results = {}
        for mode, vertices, cert in (('direct',direct,first), ('via_floor',continued,next_control)):
            r,c = cert['world_rc']
            lengths = length(frame, vertices[:-1], vertices[1:])
            vertices = vertices[np.r_[True, lengths > 0]]
            chain = np.r_[0., np.cumsum(length(frame, vertices[:-1], vertices[1:]))]
            # Insert the exact retained centers as well as the regular 250 m stations.
            controls = [0., chain[-1]]
            levels = [-170., float(bed[r,c])]
            if mode == 'via_floor':
                mid = np.flatnonzero(np.all(vertices == old_end, axis=1)).item()
                controls.insert(1, chain[mid])
                levels.insert(1, -8.)
            stations = np.unique(np.r_[np.arange(0,chain[-1],250.), controls])
            pos = np.column_stack([np.interp(stations, chain, a) for a in vertices.T])
            y,x = np.floor(pos[1:] + .5).astype(int).T
            assert np.all(native[y,x] == 0)
            fixed = np.full(stations.shape, np.nan)
            fixed[np.searchsorted(stations, controls)] = levels
            # Record what the global grid supports locally. Four wet donors
            # permit interpolation at global-grid support, not a native sounding.
            la,lo = frame.latlon(*pos.T)
            fy, fx = (la-lat[0])/(lat[1]-lat[0]), ((lo-lon[0])/(lon[1]-lon[0])) % len(lon)
            row, col = np.floor(fy).astype(int), np.floor(fx).astype(int)
            assert np.all((row>=0) & (row+1<len(lat)))
            cols = np.stack((col,(col+1)%len(lon),col,(col+1)%len(lon)))
            rows = np.stack((row,row,row+1,row+1))
            dy,dx = fy-row,fx-col
            weights = np.stack(((1-dy)*(1-dx),(1-dy)*dx,dy*(1-dx),dy*dx))
            wet = ~land[rows,cols] & np.isfinite(bed[rows,cols])
            full = wet.all(axis=0)
            deeper = full & (bed[rows,cols] < -8).all(axis=0)
            regional = np.where(full, (weights*bed[rows,cols]).sum(axis=0), np.nan)
            # Exact controls anchor a diagnostic approach; unknown native bed stays masked.
            modeled = np.interp(stations,controls,levels)
            fields = dict(station_m=stations, native_yx=pos, fixed_bed_m=fixed,
                          stage_m=np.zeros_like(stations), diagnostic_bed_m=modeled,
                          regional_bilinear_m=regional, four_wet=full, four_deeper=deeper,
                          vertices_yx=vertices, vertex_distance_m=chain)
            tile = tiles.write_tile(out, f'fj{body}_{mode}', fields, dict(
                body=body,mode=mode,pitch_m=250,world_rc=[r,c],datum='Cëaroi sea level',
                supported_native_bed='Finite fixed_bed_m only'), sorted(fields))
            results[mode] = dict(search=cert, shelf_m=float(bed[r,c]),latlon=[float(lat[r]),float(lon[c])],
                along_km=chain[-1]/1000, fixed_km=(np.array(controls)/1000).tolist(), fixed_m=levels,
                unsupported_samples=int(np.isnan(fixed).sum()),tile=tile)
        result[body] = results
    save(out / 'APPROACH.json', result)


if __name__ == '__main__':
    build(output())
