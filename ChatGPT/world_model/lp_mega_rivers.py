"""Clip the authored LP river network to native district cells for later terrain fitting."""
import numpy as np

from .contracts import ContractError
from .safe_io import file_identity, load_json, resolve_asset


# The production source is the portable vector graph registered from the author's drawing.
REFERENCE = dict(path='ChatGPT/world_model/evidence/ms27/network_r2/out/MEGA_RIVERS.json',
                 sha256='5f0bdfbcc3e7d423b900fbdca198a6c1cb2e47a7d372e0300b8fc72f2949fcf5')
RIFT_EDGE_ID = 'ink-04-e01'
RIFT_APPROACH = dict(path='ChatGPT/world_model/evidence/mr27/riftpath_r1/out/RIFT_CORRIDOR.json',
                     sha256='4a28f65f1a2165b699f0683a2746355b55ae15d405878fb240b3506331ddc9cf')


def fitting_edge(root, edge):
    """Use the dry-side approach when fitting the marked course beside the protected rift."""
    if edge['id'] != RIFT_EDGE_ID:
        return edge, None
    path = resolve_asset(root, RIFT_APPROACH['path'])
    if file_identity(path)['sha256'] != RIFT_APPROACH['sha256']:
        raise ContractError('Changed Riftlands approach geometry')
    fit = load_json(path)
    line = fit['full_edge_native_yx']
    if (fit['source'] != REFERENCE or fit['edge_id'] != edge['id'] or
            fit['rift_floor_hits'] or fit['rift_rim_guard_hits'] or
            [line[0],line[-1]] != [edge['native_yx'][0],edge['native_yx'][-1]]):
        raise ContractError('Riftlands approach conflicts with its river or protected rim')
    return dict(edge,native_yx=line), RIFT_APPROACH


def _segment_cells(a, b):
    """Ordered intervals between half-pixel faces, including each vertex's own cell."""
    cuts = [0., 1.]
    for v, w in zip(a, b):
        lo, hi = sorted((v + .5, w + .5))
        faces = np.arange(np.floor(lo) + 1, np.ceil(hi))
        if faces.size:
            cuts.extend((faces - .5 - v) / (w - v))
    t = np.unique(cuts)
    # Simultaneous crossings at a grid corner belong to a single parameter.
    t = t[np.r_[True, np.diff(t) > 8*np.finfo(float).eps]]
    t[-1] = 1.
    left = np.r_[0., t[:-1], 1.]
    right = np.r_[0., t[1:], 1.]
    mid = ((left + right)*.5)[:,None]
    cells = np.floor(a + mid*(b-a) + .5).astype(np.int32)
    cells[-1] = np.floor(b + .5).astype(np.int32)
    return cells, left, right


def _indexed(rows, kind):
    result = {}
    for row in rows:
        key = row['id']
        if not isinstance(key, str) or not key or key in result:
            raise ContractError('Missing or duplicate authored river ' + kind + ' identity')
        result[key] = row
    return result


def window(graph, box):
    """Return native guide occupancy and clipped, ordered geometry with global edge identities.

    Coordinates name native pixel centres. Raster membership uses half-open cell faces.
    The clip retains vertex-only contacts and repeated visits by the same edge.
    """
    if graph.get('schema') != 'lp-authored-mega-rivers-v1':
        raise ContractError('Unexpected LP river network schema')
    nodes = _indexed(graph['nodes'], 'node')
    edges = _indexed(graph['edges'], 'edge')
    lower, upper = np.asarray(box[:2]), np.asarray(box[2:])
    footprint = np.zeros(tuple(upper-lower), dtype=bool)
    segment_indices, fractions, coordinates = [], [], []
    visible_edges, visible_nodes = [], []

    for node in nodes.values():
        xy = np.asarray(node['native_yx'], dtype=float)
        if xy.shape != (2,) or not np.isfinite(xy).all():
            raise ContractError('Invalid LP river node coordinates')
        if ((lower-.5 <= xy) & (xy < upper-.5)).all():
            visible_nodes.append(node['id'])
            at = np.floor(xy+.5).astype(int)-lower
            footprint[tuple(at)] = True

    for code, edge in enumerate(edges.values()):
        line = np.asarray(edge['native_yx'], dtype=float)
        if (line.ndim != 2 or line.shape[1] != 2 or len(line) < 2 or not np.isfinite(line).all()
                or edge['from_node'] not in nodes or edge['to_node'] not in nodes
                or not np.array_equal(line[0], nodes[edge['from_node']]['native_yx'])
                or not np.array_equal(line[-1], nodes[edge['to_node']]['native_yx'])):
            raise ContractError('Disconnected or invalid LP river edge: ' + edge['id'])
        # A segment can cross the whole window with both vertices outside it.
        a, b = line[:-1], line[1:]
        possible = ((np.maximum(a,b) >= lower-.5) & (np.minimum(a,b) < upper-.5)).all(axis=1)
        before = len(segment_indices)
        for i in np.flatnonzero(possible):
            cells, left, right = _segment_cells(a[i], b[i])
            inside = ((lower <= cells) & (cells < upper)).all(axis=1)
            if not inside.any():
                continue
            footprint[tuple((cells[inside]-lower).T)] = True
            interval = np.array([left[inside][0], right[inside][-1]])
            endpoints = a[i] + interval[:,None]*(b[i]-a[i])
            endpoints[interval==1] = b[i]
            segment_indices.append((code, i))
            fractions.append(interval)
            coordinates.append(endpoints)
        if len(segment_indices) != before:
            info = dict(code=code,id=edge['id'],component_id=edge['component_id'],
                        from_node=edge['from_node'],to_node=edge['to_node'])
            for key in ('system_id','flow'):
                if key in edge:
                    info[key] = edge[key]
            if edge['id'] == RIFT_EDGE_ID:
                info['terrain_fit_approach'] = RIFT_APPROACH
            visible_edges.append(info)
    arrays = dict(mega_river_guide=footprint,
                  mega_river_segment_index=np.asarray(segment_indices,dtype=np.int32).reshape(-1,2),
                  mega_river_segment_fraction=np.asarray(fractions,dtype=float).reshape(-1,2),
                  mega_river_segment_yx=np.asarray(coordinates,dtype=float).reshape(-1,2,2))
    linked = {n for edge in edges.values() for n in (edge['from_node'],edge['to_node'])}
    metadata = dict(edges=visible_edges,nodes_in_window=visible_nodes,
                    native_nodes=[{key:nodes[n][key] for key in ('id','native_yx','role','water_contact','system_id')
                                   if key in nodes[n]} for n in visible_nodes],
                    isolated_point_ids=[n for n in visible_nodes if n not in linked],guide_cells=int(footprint.sum()),
                    segment_index_columns=['global_edge_code','source_segment_index'],
                    guide_role='Regional course guide in native pixel-centre coordinates. Preserve traced terminals and joins. Fit local meanders and other tributaries to terrain. Flow direction comes from source and receiver controls.')
    return arrays, metadata


def native_window(root, reference, box):
    path = resolve_asset(root,reference['path'])
    if file_identity(path)['sha256'] != reference['sha256']:
        raise ContractError('Authored LP river network identity changed')
    arrays, metadata = window(load_json(path), box)
    return arrays, dict(**reference, **metadata)
