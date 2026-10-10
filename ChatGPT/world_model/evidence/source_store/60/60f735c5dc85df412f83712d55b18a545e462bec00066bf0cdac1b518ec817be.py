"""Terrain-conditioned inland shore grades for the selected middle elevations.

This constructs source controls, not an overwrite of inherited terrain. Physical
apron widths vary by lake and by local land relief; water surfaces remain level.
"""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont
import survey_carrand_relief_v1 as survey
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json

PROFILE = PKG/'profiles/carrand_land_scaffold_v3.json'
NAMES = ('carrand', 'wuran', 'osul', 'saral')


def xyz(index, width, origin, transform):
    y = index//width + origin[0]
    x = index%width + origin[1]
    t = transform
    lat = np.deg2rad(t[3]+t[4]*x+t[5]*y)
    lon = np.deg2rad(t[0]+t[1]*x+t[2]*y)
    return np.column_stack((np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)))


def terrain_context(z, dry, q, sigma):
    """Local land-only relief: water elevations cannot manufacture a steep bank."""
    a = z[::q, ::q].astype(float)
    valid = dry[::q, ::q].astype(float)
    weight = ndi.gaussian_filter(valid, sigma, mode='nearest')
    mean = ndi.gaussian_filter(a*valid, sigma, mode='nearest')/np.maximum(weight, 1e-9)
    second = ndi.gaussian_filter(a*a*valid, sigma, mode='nearest')/np.maximum(weight, 1e-9)
    return np.log1p(np.sqrt(np.maximum(second-mean*mean, 0)))


def worker(report):
    cfg = load_json(PROFILE); inputs = cfg['inputs']; p = lambda k: ROOT/inputs[k]['path']
    for k, v in inputs.items():
        if file_identity(p(k))['sha256'] != v['sha256']: raise ValueError('Input '+k)
    selection = load_json(p('selection')); direction = load_json(p('grade_direction'))
    if not selection['approved'] or direction['family'] != 'middle': raise ValueError('Authority')
    with np.load(p('mask'), allow_pickle=False) as a: mask = a['water_feature_id']
    with np.load(p('crop'), allow_pickle=False) as a: land = a['land_final']; cls = a['cls']
    bbox = cfg['bbox_y0_y1_x0_x1']; y0, y1, x0, x1 = bbox; h, w = mask.shape
    z = survey.read_crop(p('terrain'), bbox)
    raised = np.zeros(mask.shape, bool); a = np.load(p('raise_mask'), allow_pickle=False)
    raised[1150-y0:3424-y0, :] = a[:, x0-2088:x1-2088]; del a
    removed = np.zeros(mask.shape, bool)
    with np.load(p('outlet_patch'), allow_pickle=False) as a:
        removed[1180-y0:2160-y0, 3400-x0:4680-x0] = a['remove_artificial_barrier']
    dry = (land == 1)&~np.isin(cls, (0, 1, 2, 3))&(mask == 0)&~removed
    plain = dry&(cls == 12)&raised
    world, frame = inv.geometry(load_json(p('geometry'))); t = frame.transform; radius = world.planet.radius_m/1000
    tq = cfg['terrain_sample_native_cells']
    context = terrain_context(z, dry, tq, cfg['terrain_smoothing_coarse_cells'])
    plain_index = np.flatnonzero(plain).astype(np.uint32)
    q = cfg['coarse_step_native_cells']; coarse_codes = np.zeros((math.ceil(h/q), math.ceil(w/q)), np.uint8)
    records = []; rings = []; anchors = []; used = np.zeros(mask.size, bool)
    for code, name in enumerate(NAMES, 1):
        body = mask == code
        shore = ndi.binary_dilation(body, np.ones((3, 3), bool))&dry
        if np.any(shore&~raised): raise ValueError('Shore outside raise')
        si = np.flatnonzero(shore).astype(np.uint32)
        coords = np.vstack(((si//w)/tq, (si%w)/tq))
        local = ndi.map_coordinates(context, coords, order=1, mode='nearest')
        p10, p50, p90 = np.percentile(local, (10, 50, 90))
        score = np.tanh((local-p50)/max(p90-p10, .05))
        band = cfg['lakes'][name]['base_inland_width_km']*np.exp(-cfg['terrain_width_strength']*score)
        curvature = cfg['terrain_curvature_strength']*score
        margin = cfg['minimum_shore_margin_m']+.5*(1+score)
        tree = cKDTree(xyz(si, w, (y0, x0), t))
        ii = []; dd = []; aa = []
        for start in range(0, len(plain_index), cfg['query_chunk_cells']):
            current = plain_index[start:start+cfg['query_chunk_cells']]
            chord, nearest = tree.query(xyz(current, w, (y0, x0), t), workers=1)
            distance = 2*radius*np.arcsin(np.minimum(chord/2, 1))
            keep = distance <= band[nearest]
            ii.append(current[keep]); dd.append(distance[keep]); aa.append(nearest[keep].astype(np.uint32))
        idx = np.concatenate(ii); distance = np.concatenate(dd); near = np.concatenate(aa)
        del ii, dd, aa, tree
        if np.any(used[idx]): raise ValueError('Overlapping individual apron controls; resolve at source')
        used[idx] = True
        L = selection['lakes'][name]['design_surface_m']; goal = selection['lakes'][name]['required_plain_mean_m']
        u = distance/band[near]
        basis = u+curvature[near]*u*(u-1)
        amplitude = (goal-L-float(margin[near].mean()))/float(basis.mean())
        values = (L+margin[near]+amplitude*basis).astype(np.float32)
        if amplitude <= 0 or abs(values.mean(dtype=float)-goal) > .01: raise ValueError('Plain mean')
        # This is the analytic inland grade at fixed local terrain context, not
        # the total gradient of a finished field across adjacent shoreline sectors.
        grade = amplitude/band*(1+curvature*(2*.5-1))
        effective = amplitude/band
        by, bx = np.nonzero(body); coarse_codes[by//q, bx//q] = code
        coarse_codes[(idx//w)//q, (idx%w)//q] = code
        fact = world.planet.radius_m**2*np.deg2rad(1.)**2*abs(t[1]*t[5]-t[2]*t[4])*np.sinc(t[4]/360)*np.sinc(t[5]/360)/1e6
        lat = np.deg2rad(t[3]+t[4]*(idx%w+x0)+t[5]*(idx//w+y0))
        raw = z.ravel()[idx].astype(float)
        original_ring = ndi.binary_dilation(body, np.ones((3, 3), bool), iterations=12)&plain
        old_count = int(original_ring.sum()); shared = original_ring.ravel()[idx]
        rec = dict(id='cearoi.lake.'+name, code=code, lake_surface_m=L,
            grade_character=cfg['lakes'][name]['character'], base_inland_width_km=cfg['lakes'][name]['base_inland_width_km'],
            plain_control_cells=len(idx), shore_cells=len(si), nonplain_shore_cells=int((shore&(cls!=12)).sum()),
            target_plain_mean_m=goal, fitted_plain_datum_mean_m=float(values.mean(dtype=float)),
            minimum_plain_datum_m=float(values.min()), maximum_plain_datum_m=float(values.max()),
            minimum_plain_shore_clearance_m=float((values[distance < 1e-8].astype(float)-L).min()),
            outer_regional_plain_datum_m=float(L+margin.mean()+amplitude), shape_amplitude_m=amplitude,
            terrain_context_quantiles=[float(p10), float(p50), float(p90)], terrain_context_scale=max(float(p90-p10), .05),
            inland_width_p10_p50_p90_km=np.percentile(band, (10, 50, 90)).tolist(),
            inland_grade_mean_m_per_km=float(effective.mean()), inland_grade_p10_p50_p90_m_per_km=np.percentile(grade, (10, 50, 90)).tolist(),
            grade_statistic='Equal-weight shoreline-anchor mean of full-apron rise / local apron width; m/km, not hydraulic water-surface grade.',
            plain_control_area_km2=float((fact*np.cos(lat)).sum()), plain_target_below_F80_cells=int((values<raw).sum()),
            largest_plain_rebase_down_m=float(np.maximum(raw-values, 0).max()),
            historical_12_cell_diagnostic=dict(cells=old_count, cells_in_new_apron=int(shared.sum()),
                new_datum_mean_m_on_intersection=float(values[shared].mean(dtype=float)), role='Historical diagnostic only; +35 m mean now applies to this lake\'s variable physical apron.'),
            crop_edge_plain_controls=int(np.count_nonzero((idx//w==0)|(idx//w==h-1)|(idx%w==0)|(idx%w==w-1))))
        # Three actual shoreline sectors, selected by slope rank, make local
        # variation reviewable without inventing independent illustrative curves.
        order = np.argsort(effective)
        examples = [order[round(frac*(len(si)-1))] for frac in (.1, .5, .9)]
        rec['example_sectors'] = [dict(native_index=int(si[j]), width_km=float(band[j]),
            curvature=float(curvature[j]), margin_m=float(margin[j]),
            grade_m_per_km=float(effective[j])) for j in examples]
        records.append(rec)
        rings.append((idx, values, np.full(len(idx), code, np.uint8), distance.astype(np.float32), si[near]))
        anchors.append((si, np.full(len(si), code, np.uint8), band.astype(np.float32), curvature.astype(np.float32), margin.astype(np.float32), score.astype(np.float32)))
        del body, shore, original_ring, idx, distance, near, raw, values, u, basis, by, bx
    _, near = ndi.distance_transform_edt(coarse_codes == 0, return_indices=True)
    levels = np.array([0, *[r['outer_regional_plain_datum_m'] for r in records]])
    coarse = ndi.gaussian_filter(levels[coarse_codes[tuple(near)]], cfg['coarse_smoothing_sigma_cells'], mode='nearest').astype(np.float32)
    data = {key: np.concatenate([v[j] for v in rings]) for j, key in enumerate(('native_plain_index', 'native_plain_datum_m', 'native_plain_lake_code', 'native_inland_distance_km', 'native_nearest_shore_index'))}
    data.update({key: np.concatenate([v[j] for v in anchors]) for j, key in enumerate(('native_shore_index', 'native_shore_lake_code', 'shore_inland_width_km', 'shore_curvature', 'shore_margin_m', 'shore_terrain_score'))})
    data.update(coarse_plain_datum_m=coarse, coarse_valid=raised[::q, ::q], native_origin_yx=np.array([y0, x0], np.int32), native_shape=np.array([h, w], np.int32))
    data['native_shore_minimum_m'] = np.concatenate([np.full(r['shore_cells'], r['lake_surface_m']+2, np.float32) for r in records])
    if not np.all(data['native_plain_datum_m'] >= 500): raise ValueError('Floor')
    payload = report.with_name('CARRAND_MIDDLE_LAND_SCAFFOLD_v3.npz')
    with payload.open('xb') as f: np.savez_compressed(f, **data)
    out = report.with_name('CARRAND_MIDDLE_LAND_SCAFFOLD_v3.json')
    r = dict(schema='carrand-terrain-conditioned-inland-grades-v1', selected_family='middle', inputs=inputs,
        lakes=records, parameters={k: v for k, v in cfg.items() if k not in ('inputs',)},
        scope=cfg['scope'], consumer_rule=cfg['consumer_rule'],
        native_application_predicate='R138 AND land_final==1 AND cls==12 AND water_feature_id==0 AND outside removed barrier; coarse_valid is interpolation support only.',
        native_formula='H + margin(anchor) + amplitude * [u + curvature(anchor)*u*(u-1)], u=great-circle distance from nearest dry-shore anchor / terrain-conditioned width(anchor); amplitude independently fits own variable-apron mean to H+35.',
        mean_support='Separate variable physical shore-to-inland apron for each lake, excluding all water and nonplain classes. The old uniform 12-cell ring is retained only as a historical diagnostic.',
        distance_method='Nearest dry-shore cell centre by spherical 3D chord; great-circle distance converted in km. Zero at first dry cell, native raster shoreline precision.',
        terrain_context='Land-only local F80 height standard deviation at 4-cell sampling / 3-coarse-cell Gaussian sigma, bilinearly sampled at each shore anchor, log1p and robust per-lake scaling. High relief narrows and steepens the approach; low relief broadens it. No random shoreline sectors.',
        regional_lattice_role='Smoothed outer apron support only, not a seamless final terrain field. Exact controls and differing neighbouring shoreline sectors need source-stage blending.',
        native_origin_yx=[y0,x0], native_shape=[h,w], plain_control_cells=len(data['native_plain_index']), all_dry_shore_constraint_cells=len(data['native_shore_index']),
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        numerical_assignments_author_selected=False, prior_terrain_arrays_modified=False, approved_water_footprint_modified=False,
        nonplain_terrain_replaced=False, source_stage_integration_complete=False, physical_shore_relief_complete=False, solve_ready=False,
        unresolved=['Carry controls through repaired source producers, preserving authored feature relief and summit/base relationships.',
            'Prove final slopes and seams across nearest-shore sector boundaries, nonplain features and the full R138 extent.',
            'Geodesic proximity is control support, not a catchment or a flow path; terrain features and valley routes govern production blending.',
            'Resolve connecting-channel/receiver levels, beds, forcing and catchments separately.'])
    write_new_json(out, r)
    plate = report.with_name('CARRAND_MIDDLE_LAND_SCAFFOLD_v3.png')
    render(mask, cls, raised, removed, data, r, plate)
    for k,v in inputs.items():
        if file_identity(p(k))['sha256'] != v['sha256']: raise ValueError('Source changed '+k)
    write_new_json(report, dict(passed=True, solve_ready=False, plain_control_cells=r['plain_control_cells'],
        shore_constraint_cells=r['all_dry_shore_constraint_cells'], artifacts={p.name:file_identity(p) for p in (payload, out, plate)}))


def render(mask, cls, raised, removed, data, record, path):
    outw, outh = 1000, 836; h, w = mask.shape
    py = np.minimum((np.arange(outh)*h/outh).astype(int), h-1); px = np.minimum((np.arange(outw)*w/outw).astype(int), w-1)
    sampled = mask[np.ix_(py,px)]; classes = cls[np.ix_(py,px)]; region = raised[np.ix_(py,px)]
    rgb = np.full((outh,outw,3), (230,232,222), np.uint8)
    rgb[region&(classes==12)] = (226,216,191)
    rgb[region&~np.isin(classes,(0,1,2,3,12))] = (158,164,151)
    palette = {1:(57,131,188),2:(36,155,127),3:(126,102,183),4:(62,129,145),5:(103,180,184)}
    for code, colour in palette.items(): rgb[sampled==code] = colour
    # Display local full-apron secant grade, sampled from its terrain-conditioned anchor.
    si=data['native_shore_index']; order=np.argsort(si); anchor=np.searchsorted(si[order],data['native_nearest_shore_index'])
    bands=data['shore_inland_width_km'][order][anchor]
    amp=np.array([0,*[v['shape_amplitude_m'] for v in record['lakes']]])
    grade=amp[data['native_plain_lake_code']]/bands
    a=np.clip((grade-.7)/4.5,0,1); lo=np.array([239,201,114]); hi=np.array([156,61,56])
    idx=data['native_plain_index']; v=np.minimum(((idx//w)*outh/h).astype(int),outh-1); u=np.minimum(((idx%w)*outw/w).astype(int),outw-1)
    rgb[v,u]=(lo*(1-a[:,None])+hi*a[:,None]).astype(np.uint8)
    rgb[removed[np.ix_(py,px)]]=(103,180,184)
    im=Image.new('RGB',(1770,1280),'white'); im.paste(Image.fromarray(rgb),(35,170)); d=ImageDraw.Draw(im)
    f=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n); b=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    ink=(26,47,61); muted=(76,88,95)
    d.text((35,25),'Carrand | middle: varied grades inland from each shoreline',font=b(32),fill=ink)
    d.text((35,75),'Different average approaches between lakes; gentler and steeper sectors within every lake, guided by local terrain.',font=f(23),fill=muted)
    d.text((35,120),'Selected water elevations retained  •  Source controls for the terrain build',font=f(20),fill=muted)
    approval=load_json(ROOT/record['inputs']['saral_approval']['path']); saral=load_json(ROOT/approval['control']['path'])
    for feat in saral['features']:
        key=next((k for k in feat if k.startswith('course')),None)
        if key:
            d.line([(35+(x-2100)*outw/w,170+(y-1120)*outh/h) for y,x in feat[key]],fill=(112,69,36),width=3 if feat['id']=='saral.main' else 1)
    for rec in record['lakes']:
        sy,sx=np.nonzero(sampled==rec['code']); j=int(np.argmin((sy-sy.mean())**2+(sx-sx.mean())**2))
        name=rec['id'].rsplit('.',1)[-1].title(); label=f"{name}  {5*round(rec['lake_surface_m']/5):,.0f} m"
        tw=d.textlength(label,font=b(21)); x=max(40,min(35+sx[j]-tw/2,1030-tw)); y=170+sy[j]-12
        d.text((x,y),label,font=b(21),fill=ink,stroke_width=1,stroke_fill=(239,243,236))
    d.text((1080,150),'Rise above lake (m) / distance inland (km)',font=b(22),fill=ink)
    for i,rec in enumerate(record['lakes']):
        y=193+i*204; name=rec['id'].rsplit('.',1)[-1].title()
        d.text((1080,y),f"{name}: {rec['grade_character']}",font=b(21),fill=ink)
        d.text((1080,y+29),f"Mean approach {rec['inland_grade_mean_m_per_km']:.1f} m/km; plain mean = lake +35 m",font=f(17),fill=muted)
        x0,y0,x1,y1=1120,y+62,1710,y+163
        for height in (0,35,70):
            yy=y1-height/90*(y1-y0); d.line((x0,yy,x1,yy),fill=(220,226,229));d.text((1084,yy-8),str(height),font=f(14),fill=muted)
        for tick in (0,20,40,60):
            xx=x0+tick/80*(x1-x0);d.line((xx,y0,xx,y1),fill=(235,237,237));d.text((xx-5,y1+5),str(tick),font=f(14),fill=muted)
        for sector,col in zip(rec['example_sectors'],((214,171,90),(170,105,52),(133,54,55))):
            u=np.linspace(0,1,100); distance=u*sector['width_km']; height=sector['margin_m']+rec['shape_amplitude_m']*(u+sector['curvature']*u*(u-1))
            d.line(list(zip(x0+distance/80*(x1-x0),y1-height/90*(y1-y0))),fill=col,width=3)
    d.text((35,1030),'Apron colour: gold = gentler approach; red = steeper approach. Grey = existing terrain features.',font=f(19),fill=ink)
    d.text((1080,1040),'Curves: gentler / middle / steeper shore sectors',font=f(18),fill=ink)
    for j,line in enumerate(('The surrounding-plain mean is measured on each lake\'s varying inland apron. The old equal-width ring is a historical diagnostic.',
        'Widths and the per-lake grade assignments are design choices implementing your direction; this plate does not show finished terrain.',
        'Mountain relief, local shore transitions and apron joins still require the source-stage build. Lake masks and approved river / falls geography are preserved.')):
        d.text((35,1110+j*37),line,font=f(19),fill=muted)
    im.save(path)


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(survey.__file__), Path(inv.__file__))))
