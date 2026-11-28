"""Independently read the two 50 m terrains and measure real bank, bed and rock-spur geometry."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
import rasterio
from rasterio.features import shapes
from scipy import ndimage
from scipy.spatial import cKDTree

from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent
PITCH = 50.0
AXES = ('LP_trunk_531', 'LP_branch_o1605', 'LP_branch_LP_trunk_531_r2')


def read_bands(path):
    with rasterio.open(path) as src:
        assert (src.count, src.height, src.width) == (2, 440, 520)
        assert src.res == (PITCH, PITCH) and src.nodata == -9999
        assert src.transform.b == src.transform.d == 0
        data = src.read()
        assert np.isfinite(data).all()
        return data, src.transform, src.crs


def pixels(xy, transform, shape):
    rc = np.column_stack(((transform.f-xy[:, 1])/PITCH, (xy[:, 0]-transform.c)/PITCH))
    raw = np.floor(rc).astype(int)
    inside = np.all((raw >= 0) & (raw < shape), axis=1)
    r, c = raw.clip(0, np.array(shape)-1).T
    return r, c, inside


def percentiles(values):
    if not len(values):
        return None
    return np.percentile(values, [50, 90, 95, 99]).tolist()


def in_common_interior(mask):
    padded = np.pad(mask, 1)
    return ndimage.distance_transform_edt(padded)[1:-1, 1:-1]*PITCH > 325.


def curve_stations(mask, interior, transform):
    """Heading change across two 250 m chords, measured every 50 m of raster outline.

    Smooth coordinates over 75 m solely for measurement of the pixel staircase.
    Retain only places where both rasters supply an editable 325 m neighbourhood.
    """
    points, turns = [], []
    straight = tested_chords = 0
    for geom, _ in shapes(mask.astype('uint8'), mask=mask, transform=transform):
        for coords in geom['coordinates']:
            ring = np.asarray(coords)
            arc = np.r_[0., np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]
            count = round(arc[-1]/PITCH)
            if count < 30:
                continue
            uniform = np.arange(count)*arc[-1]/count
            xy = np.column_stack([np.interp(uniform, arc, ring[:, i]) for i in (0, 1)])
            centre = ndimage.gaussian_filter1d(xy, 1.5, axis=0, mode='wrap')
            before = centre-np.roll(centre, 5, axis=0)
            after = np.roll(centre, -5, axis=0)-centre
            norm = np.linalg.norm(before, axis=1)*np.linalg.norm(after, axis=1)
            cos = np.sum(before*after, axis=1)/np.maximum(norm, 1.e-9)
            angle = np.rad2deg(np.arccos(np.clip(cos, -1, 1)))
            rows, cols, valid = pixels(xy, transform, mask.shape)
            keep = valid & interior[rows, cols] & (norm > 1)
            # A 1.5 km bank reach is unusually straight on this display when all
            # 31 samples stay within one terrain cell of the end-to-end chord.
            span = 15
            if count > 2*span+1:
                start = np.roll(centre, span, axis=0)
                end = np.roll(centre, -span, axis=0)
                chord = end-start
                length = np.linalg.norm(chord, axis=1)
                normal = np.column_stack((-chord[:,1],chord[:,0]))/np.maximum(1.,length[:,None])
                departure = np.zeros(count)
                for k in range(-span+1, span):
                    difference = np.roll(centre,k,axis=0)-start
                    departure = np.maximum(departure,np.abs(np.sum(normal*difference,axis=1)))
                eligible = ndimage.minimum_filter1d(keep.astype('uint8'),2*span+1,mode='wrap') > 0
                tested_chords += int(eligible.sum())
                straight += int(np.sum(eligible & (length >= 1450.) & (departure <= PITCH)))
            points.append(xy[keep])
            turns.append(angle[keep])
    if not turns:
        return np.empty((0, 2)), np.empty(0), straight, tested_chords
    return np.concatenate(points), np.concatenate(turns), straight, tested_chords


def sharp_sites(xy, angles):
    if not len(angles):
        return []
    available = np.ones(len(angles), bool)
    tree = cKDTree(xy)
    picked = []
    for index in np.argsort(angles)[::-1]:
        if angles[index] < 45:
            break
        if available[index]:
            picked.append(index)
            available[tree.query_ball_point(xy[index], 600.)] = False
    return picked


def contour_pair(left, right, interior, transform):
    sources = [curve_stations(v, interior, transform) for v in (left, right)]
    summaries = []
    for xy, angle, linear, tested in sources:
        summaries.append(dict(
            measured_stations=len(angle), length_proxy_km=len(angle)*PITCH/1000.,
            turns_deg_p50_p90_p95_p99=percentiles(angle),
            turns_over_45_deg=int((angle > 45).sum()),
            turns_over_75_deg=int((angle > 75).sum()),
            sharp_sites_45_deg_600m_apart=len(sharp_sites(xy, angle)),
            tested_1500m_reaches=tested,straight_1500m_reaches=linear,
            straight_1500m_fraction=linear/tested if tested else None,
        ))
    xy0, ang0 = sources[0][:2]
    xy1, ang1 = sources[1][:2]
    matches = []
    if len(xy1):
        tree = cKDTree(xy1)
        for i in sharp_sites(xy0, ang0):
            distance, near = tree.query(xy0[i])
            if distance > 1000:
                continue
            # Allow a moving tip a 250 m search around its nearest new bank.
            adjacent = tree.query_ball_point(xy1[near], 250.)
            matches.append(dict(xy=xy0[i].tolist(), nearest_new_m=float(distance),
                                before_deg=float(ang0[i]), after_deg=float(ang1[adjacent].max())))
    return dict(previous=summaries[0], candidate=summaries[1], matched_sites=matches,
                matched_count=len(matches), matched_peak_turn_reduction_p50_deg=(
                    float(np.median([p['before_deg']-p['after_deg'] for p in matches])) if matches else None))


def sections_for_map(data, xy, normal, transform):
    offsets = np.arange(-6750., 6751., PITCH)
    rr, cc, inside = pixels(xy+offsets[:, None]*normal, transform, data.shape[1:])
    z = data[0, rr, cc]
    wet = (data[1, rr, cc] != -9999.) & inside
    known = (z != -9999.) & inside
    centre = len(offsets)//2
    group, _ = ndimage.label(wet)
    connected = (group == group[centre]) & wet[centre]
    ids = np.flatnonzero(connected)
    width = None
    if len(ids) and ids[0] > 0 and ids[-1] < len(z)-1 and known[ids[0]-1] and known[ids[-1]+1]:
        width = float(len(ids)*PITCH)
    dry = known & ~wet
    edges = np.diff(np.r_[False, dry, False].astype(int))
    spurs = []
    for start, stop in zip(np.where(edges == 1)[0], np.where(edges == -1)[0]):
        if start > 0 and stop < len(wet) and wet[start-1] and wet[stop] and stop-start >= 3:
            spurs.append(dict(start_m=float(offsets[start]),span_m=(stop-start)*PITCH,
                              summit_m=float(z[start:stop].max())))
    return dict(width_m=width, axis_bed_m=float(z[centre]) if wet[centre] else None,
                rock_spurs=spurs, wet_bed_m=[float(v) if flag else None for flag,v in zip(wet,z)],
                terrain_m=[float(v) if flag else None for flag,v in zip(known,z)])


def resolved(path, store, job):
    path = Path(path)
    if path.is_absolute():
        return path
    choices = [store/path, job/path]
    return next(p for p in choices if p.is_file())


def run(out):
    project = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=project)
    store = Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    v3 = load_json(EV/'fv30/build_r3/out/BUILD.json')
    previous = store/v3['paths'][1]
    before_npz = store/v3['paths'][2]
    previous_read = load_json(EV/'fv30/check_r4/out/CHECK.json')
    records = sorted(HERE.glob('build_r*/out/BUILD.json'),key=lambda p:int(p.parents[1].name.split('_r')[1]))
    record = records[-1]
    trial = load_json(record)
    candidate = resolved(trial.get('candidate', trial.get('candidate_path')), store, record.parent)
    restart = resolved(trial['restart'], store, record.parent)
    manifest = load_json(store/v3['release'])
    assert file_identity(previous) == manifest['files'][v3['paths'][1]]
    assert file_identity(before_npz) == manifest['files'][v3['paths'][2]]
    old, geo, crs = read_bands(previous)
    new, new_geo, new_crs = read_bands(candidate)
    assert crs == new_crs and geo == new_geo
    known0, known1 = old[0] != -9999., new[0] != -9999.
    w0, w1 = old[1] != -9999., new[1] != -9999.
    assert np.all(new[1,w1] == 0) and np.all(known1[w1]) and np.all(new[0,w1] < 0)
    assert np.all(new[0,known1 & ~w1] >= 0)
    ids = {f['id']:str(f['i']) for f in v3['features']}
    with np.load(before_npz) as b, np.load(restart) as nxt:
        original = (b['protected'] & ~b['collar']) | b['native_marine'] | b['fresh'] | b['foreign_wins']
        signed = original & known0
        from ownership import source_cells
        kind,slot,constructed,tiles=source_cells(store,geo,known0.shape)
        local=np.isin(slot,[rec['i'] for rec in v3['features']])
        changed_local=nxt['regraded_local']
        assert np.array_equal(nxt['legacy_wet'],signed)
        assert np.all(signed[changed_local] & local[changed_local] & (kind[changed_local]==1))
        assert np.array_equal(old[0,changed_local],constructed[changed_local])
        assert np.all(b['foreign_bed_m'][changed_local]==-9999) and not any(b[q][changed_local].any() for q in ['foreign_wins','fresh'])
        np.testing.assert_array_equal(old[1,b['native_marine']&signed],new[1,b['native_marine']&signed])
        assert np.array_equal(old[1,signed],new[1,signed]) and np.all(w1[signed])
        protected_signed=signed&~changed_local
        np.testing.assert_array_equal(old[:,protected_signed],new[:,protected_signed])
        assert known1.all(),'A land or marine cell is missing its height'
        assert (nxt['glacial_margin_metres'][signed]>0).all(),'A fixed wet cell lacks a physical inlet'
        protected = nxt['protected'].astype(bool)
        assert protected.shape == known0.shape
        anchor = np.atleast_2d(nxt['anchor_xy'])
        ar,ac,inside=pixels(anchor,geo,w1.shape)
        assert not changed_local[ar[inside],ac[inside]].any()
        with np.load(store/v3['sources']['profiles']) as controls_archive:
            for rec in v3['features']:
                if rec['role']>4:continue
                i=rec['i'];lo,hi=controls_archive['feature_offsets'][i:i+2]
                s=controls_archive['chainage_m'][lo:hi]
                original=b[str(i)];line=nxt[str(i)]
                p0=np.column_stack([np.interp(s,original[:,0],original[:,k]) for k in (1,2)])
                p1=np.column_stack([np.interp(s,line[:,0],line[:,k]) for k in (1,2)])
                assert np.max(np.linalg.norm(p1-p0,axis=1))<.01,(rec['id'],'authored vertex moved')
                rr,cc,in_map=pixels(p1,geo,w1.shape)
                assert w1[rr[in_map],cc[in_map]].all(),(rec['id'],'dry drawn control')
        before_lines = {name:b[ids[name]] for name in AXES}
        after_lines = {name:nxt[ids[name]] for name in AXES}
    fork = np.asarray(previous_read['source_fork_xy'])
    assert np.linalg.norm(anchor[:,:2]-fork,axis=1).min()<.1,'Missing registered fork control'
    r,c,_ = pixels(fork[None,:],geo,w1.shape)
    assert old[0,r[0],c[0]] == new[0,r[0],c[0]] and w1[r[0],c[0]]
    groups,_ = ndimage.label(w1)
    fork_group = groups[r[0],c[0]]
    edge_labels=np.unique(np.r_[groups[0],groups[-1],groups[:,0],groups[:,-1]])
    closed_sea=w1 & ~np.isin(groups,edge_labels[edge_labels>0])
    assert not closed_sea.any(),'Panel contains enclosed sea-level water'
    controls = []
    for name in AXES:
        original_line, line = before_lines[name], after_lines[name]
        assert np.isfinite(line).all() and line.shape[1] >= 5
        original_xy = original_line[:,1:3]
        xy = line[:,1:3]
        source_stations=original_line[:,0]
        source_xy=np.column_stack([np.interp(line[:,0],source_stations,original_line[:,k]) for k in (1,2)])
        offsets_from_drawn=np.linalg.norm(xy-source_xy,axis=1)
        assert offsets_from_drawn.max()<=265.001,(name,'outside the marked corridor',offsets_from_drawn.max())
        assert np.linalg.norm(xy-fork,axis=1).min() < 50.,name
        for index in (0,-1):
            assert np.linalg.norm(xy[index]-original_xy[index])<.1,(name,'endpoint',index)
        rr,cc,inside = pixels(xy,geo,w1.shape)
        tested = inside & w0[rr,cc]
        assert tested.any() and np.all(groups[rr[tested],cc[tested]]==fork_group),(name,'disconnected inherited route')
        controls.append(dict(name=name,on_original_wet_axis=int(tested.sum()),inside=int(inside.sum()),
            connected_fine_stations=int((inside & (groups[rr,cc]==fork_group)).sum()),
            maximum_distance_to_prior_line_m=float(cKDTree(original_xy).query(xy)[0].max())))
    common = in_common_interior(known0 & known1 & ~signed)
    levels = {'shore':(w0,w1)}
    for d in (25.,50.,75.):
        levels[f'bed_minus_{int(d)}m'] = (w0 & (old[0]<=-d), w1 & (new[0]<=-d))
    curves = {k:contour_pair(left,right,common,geo) for k,(left,right) in levels.items()}
    shared_dry = known0 & known1 & ~w0 & ~w1 & ~signed
    shared_wet = w0 & w1 & ~signed
    dry_change = abs(new[0,shared_dry]-old[0,shared_dry])
    wet_change = abs(new[0,shared_wet]-old[0,shared_wet])
    assert (dry_change>.1).any() and (wet_change>.1).any(),'No changed physical walls or bed'
    sections = []
    width_pairs, spur_pairs = [], []
    for name,line in before_lines.items():
        for station in np.arange(500., line[-1,0], 1000.):
            j=np.searchsorted(line[:,0],station)
            if j<3 or j>=len(line)-3:
                continue
            xy=line[j,1:3]
            tangent=line[j+2,1:3]-line[j-2,1:3]
            length=np.linalg.norm(tangent)
            if length<1:
                continue
            normal=np.array([-tangent[1],tangent[0]])/length
            rr,cc,ok=pixels(xy[None,:],geo,w0.shape)
            if not ok[0] or not common[rr[0],cc[0]] or not (w0&w1)[rr[0],cc[0]]:
                continue
            pair=[sections_for_map(z,xy,normal,geo) for z in (old,new)]
            if all(v['width_m'] is not None for v in pair):
                width_pairs.append([v['width_m'] for v in pair])
            if all(v['rock_spurs'] for v in pair):
                spur_pairs.append([v['rock_spurs'] for v in pair])
            sections.append(dict(name=name,station_m=float(station),xy=xy.tolist(),
                                 profiles=[{k:v[k] for k in ('width_m','axis_bed_m','rock_spurs')} for v in pair]))
    selected = previous_read['selected_section']
    profile = [sections_for_map(z,np.array(selected['xy']),np.array(selected['cross_axis']),geo) for z in (old,new)]
    elevations = dict(original_wet=int(w0.sum()),new_wet=int(w1.sum()),
        original_measured=int(known0.sum()),new_measured=int(known1.sum()),resolved_blanks=int((~known0 & known1).sum()),
        retired_known=int((known0 & ~known1).sum()),known_dry_to_wet=int((~w0 & w1 & known0).sum()),
        previous_blank_to_wet=int((~known0 & w1).sum()),
        wet_to_dry=int((w0 & ~w1 & known1).sum()),changed_common_dry=int((dry_change>.1).sum()),
        changed_common_bed=int((wet_change>.1).sum()),common_dry_absolute_change_m=percentiles(dry_change),
        common_wet_absolute_change_m=percentiles(wet_change))
    result=dict(status='PASS',registry=declared.record()['registry_sha256'],baseline=v3['paths'][1],
        candidate=str(candidate),candidate_identity=file_identity(candidate),restart_identity=file_identity(restart),
        pitch_m=PITCH,shape=list(w0.shape),protected_numeric_exact=int(protected_signed.sum()),anchor_count=len(anchor),
        immutable_control_pixels_including_fork=int(protected.sum()),verified_local_regraded=int(changed_local.sum()),
        inherited_wet_stage_exact=int(signed.sum()),source_ownership=tiles,
        fork_xy=fork.tolist(),fork_bed_m=float(new[0,r[0],c[0]]),fork_stage_m=float(new[1,r[0],c[0]]),
        connected_approaches=controls,detached_sea_cells=int(closed_sea.sum()),actual_raster=elevations,contours=curves,
        common_editable_interior_cells=int(common.sum()),matched_cross_sections=len(width_pairs),
        sections_with_spurs_both_versions=len(spur_pairs),cross_sections=sections,
        selected_section=dict(name=selected['name'],station_m=selected['station_m'],xy=selected['xy'],
            cross_axis=selected['cross_axis'],profiles=profile),
        projected_offsets_m=np.arange(-6750.,6751.,PITCH).tolist(),
        limits='Measured turn and relief changes describe this one mapped window. Newly surfaced former gaps are excluded from same-ground shape comparisons. Authored forks and genuine glacial headlands can retain sharp turns.')
    if trial.get('dry_shore'):
        former=load_json(HERE/'build_r7/out/BUILD.json')
        prior,prior_geo,prior_crs=read_bands(former['candidate'])
        np.testing.assert_array_equal(prior[1],new[1])
        np.testing.assert_array_equal(prior[0,w1],new[0,w1])
        assert geo==prior_geo and crs==prior_crs
        changed=(np.abs(prior[0]-new[0])>.01)&~w1
        r0,c0=332,271
        window=np.s_[r0-14:r0+14,c0-14:c0+14]
        assert changed[window].any()
        result['dry_hollow']=dict(corrected_cells=int(changed.sum()),cells_at_southern_spur=int(changed[window].sum()),
            prior_min_m=float(prior[0][window][changed[window]].min()),corrected_min_m=float(new[0][window][changed[window]].min()),
            wet_bed_and_stage_identical_to_previous_render=True)
    (out/'CHECK.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
