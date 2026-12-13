"""Construct one synthetic layered canyon target for a later joint terrain fit."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import scipy
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import BSpline, PchipInterpolator
from scipy.ndimage import maximum_filter

from world_model.district_descriptors import _d8_receivers
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


PITCH = 50.
OUTER = 6000.
CROP = 4350.
STRATA = np.array([-50., 0., 160., 360., 440., 555., 745., 835., 890., 970.])
RETREAT = np.array([-60., 0., 205., 322., 457., 698., 803., 882., 991., 1130.])
MATERIAL_BOUNDARIES = STRATA[[2, 3, 4, 5, 6, 8]]
LEVEL_GRID = np.linspace(STRATA[0], STRATA[-1], 4097)
RETREAT_GRID = PchipInterpolator(STRATA, RETREAT)(LEVEL_GRID)
MATERIALS = ['floor', 'talus', 'lower competent bed', 'lower recess',
             'weak bench', 'upper scarp', 'weathered rim', 'mesa cap']
PROCESSES = ['outside front', 'trunk', 'primary arm', 'secondary tributary',
             'tertiary tributary', 'headward alcove']
SECTIONS_M = [-3250., -2475., 2525.]


def smoothstep(unit):
    unit = np.clip(unit, 0., 1.)
    return unit * unit * (3. - 2. * unit)


def rock_fields(x, y):
    """Gently dipping beds with connected resistant and recessed strike zones."""
    strike = (0.84*x + 0.54*y + 155.*np.sin(y/1120.) + 76.*np.sin((x-y)/560.))
    across = (-0.54*x + 0.84*y + 210.*np.sin(x/1480.))
    datum = 19.*np.sin(across/1700.) + 12.*np.sin((strike+350.)/960.) + 0.003*x
    bench_retreat = 1. + .28*np.sin(strike/620.) + .19*np.sin(across/355.)
    scarp_retreat = 1. + .20*np.sin((strike + across*.31)/365.) + .10*np.sin(across/770.)
    fabric = (strike, across, bench_retreat, scarp_retreat)
    return datum, fabric


def cap_surface(x, y, datum):
    """Describe the unincised upper surface with broad warped divides."""
    return (919. + 1.25*datum + 26.*np.cos((.67*x-.43*y-250.)/1470.)
            + 16.*np.sin((.30*x+.72*y+900.)/1370.)
            + 9.*np.cos((.91*x+.30*y-670.)/680.))


class Reach:
    """One graded parent, tributary or blind headcut in the manufactured graph."""
    def __init__(self, name, process, knots, stages, widths, retreat):
        self.name = name
        self.process = process
        self.knots = np.asarray(knots, dtype=float)
        self.chainage = np.r_[0., np.cumsum(np.linalg.norm(np.diff(self.knots, axis=0), axis=1))]
        if process >= 3:
            # Internal side-reach points steer the channel. A clamped curve
            # keeps the junction and head while softening short angular jogs.
            ends = np.repeat(self.chainage[[0, -1]], 3)
            interior = 0.5*(self.chainage[1:-2]+self.chainage[2:-1])
            self.path = BSpline(np.r_[ends[:3], interior, ends[3:]], self.knots, 2)
        else:
            self.path = PchipInterpolator(self.chainage, self.knots, axis=0)
        self.stage = PchipInterpolator(self.chainage, stages)
        self.width = PchipInterpolator(self.chainage, widths)
        self.retreat = PchipInterpolator(self.chainage, retreat)
        self.stages = list(map(float, stages))
        self.widths = list(map(float, widths))
        self.retreats = list(map(float, retreat))

    @property
    def length(self):
        return float(self.chainage[-1])

    def stations(self):
        return np.linspace(0., self.length, int(np.ceil(self.length/33.)) + 1)

    def record(self):
        return dict(reach=self.name, process=PROCESSES[self.process],
                    knots_xy_m=self.knots.tolist(), stage_knots_m=self.stages,
                    half_width_knots_m=self.widths,
                    relative_retreat_knots=self.retreats, chainage_m=self.length)


def get_primary(axis, floor, baseline):
    """Keep the established three exact floor corridors and their sampled stages."""
    guides = {
        'trunk': [(-0., -6000.), (800., -2640.), (-360., -1080.), (160., 80.)],
        'west arm': [(160., 80.), (-560., 1280.), (-1840., 2440.), (-2800., 3520.)],
        'east arm': [(160., 80.), (880., 1200.), (1720., 2600.), (2600., 3840.)],
    }
    primary = {}
    for name, knots in guides.items():
        knot_array = np.asarray(knots)
        centre_at_y = PchipInterpolator(knot_array[:, 1], knot_array[:, 0])
        min_y, max_y = knot_array[0, 1], knot_array[-1, 1]
        station_y = np.r_[min_y, axis[(axis > min_y) & (axis < max_y)][::3], max_y]
        station_x = centre_at_y(station_y)
        stage = []
        for sx, sy in zip(station_x, station_y):
            row = np.argmin(np.abs(axis-sy))
            if not floor[row].any():
                row -= 1
            columns = np.flatnonzero(floor[row])
            column = columns[np.argmin(np.abs(axis[columns]-sx))]
            stage.append(baseline[row, column])
        s = np.linspace(0., 1., len(station_y))
        if name == 'trunk':
            widths = 182. + 30.*np.sin(2*np.pi*s + 0.4)
            retreat = 0.81 + 0.17*np.sin(6.4*s + 0.8) + 0.06*np.sin(18.*s)
            process = 1
        else:
            phase = 0.5 if name == 'west arm' else 2.
            widths = (123. + 20.*np.sin(7.*s + phase)) * (1. - .31*s**4)
            retreat = (.82 + .15*np.sin(5.4*s + phase)) * (1. - .31*s**6)
            process = 2
        primary[name] = Reach(name, process, np.column_stack((station_x, station_y)),
                              stage, widths, retreat)
    return primary


def tributary(parent, join_y, name, coordinates, head_z, head_scale, width, process=3):
    stations = parent.stations()
    parent_xyz = parent.path(stations)
    j = int(np.argmin(np.abs(parent_xyz[:, 1]-join_y)))
    grade = float(parent.stage(stations[j]))
    knots = np.vstack((parent_xyz[j], coordinates))
    distance = np.r_[0., np.cumsum(np.linalg.norm(np.diff(knots, axis=0), axis=1))]
    s = distance / distance[-1]
    levels = grade + (head_z-grade) * (0.60*s + 0.40*s**2.4)
    widths = width*(1.-.77*s**1.45)
    retreat = (0.89 - .17*s + .085*np.sin(5.*s)) * head_scale
    return Reach(name, process, knots, levels, widths, retreat)


def build_graph(axis, floor, baseline):
    primary = get_primary(axis, floor, baseline)
    trunk, west, east = primary.values()
    lower_w = tributary(trunk, -3090., 'west fault tributary',
                        [(80., -3280.), (-900., -2900.), (-1670., -2625.), (-2480., -1960.)],
                        701., 1.00, 81.)
    lower_e = tributary(trunk, -1800., 'east hanging tributary',
                        [(1280., -1690.), (1660., -1120.), (2460., -1190.), (3220., -630.)],
                        803., .77, 60.)
    upper_w = tributary(west, 1430., 'west re-entrant tributary',
                        [(-1620., 1360.), (-2110., 1780.), (-2850., 1670.), (-4110., 2340.)],
                        740., .92, 60.)
    upper_e = tributary(east, 2680., 'east rim tributary',
                        [(2450., 2400.), (3110., 2200.), (3260., 1630.), (3870., 1000.)],
                        780., .86, 65.)
    divide = tributary(east, 1890., 'divide tributary',
                       [(1090., 2300.), (650., 2480.), (320., 2890.), (110., 3730.)],
                       790., .82, 57.)
    inner_w = tributary(west, 2510., 'western headward alcove',
                       [(-1570., 2630.), (-1160., 3150.), (-1230., 3670.)],
                       776., .72, 43., 5)
    elbow = tributary(trunk, -915., 'trunk headward alcove',
                      [(-895., -510.), (-1310., -540.), (-1680., -710.)],
                      826., .69, 43., 5)
    lower_fork = tributary(lower_w, -2715., 'west tributary side fork',
                           [(-1350., -3150.), (-1600., -3670.), (-2300., -4050.)],
                           813., .62, 39., 4)
    upper_fork = tributary(upper_e, 2120., 'rim tributary side fork',
                           [(3650., 2090.), (4070., 2400.)],
                           829., .60, 36., 4)
    divide_fork = tributary(divide, 2460., 'divide tributary side fork',
                            [(784., 2890.), (1030., 3200.)],
                            817., .59, 31., 4)
    return list(primary.values()) + [lower_w, lower_e, upper_w, upper_e, divide,
                                     inner_w, elbow, lower_fork, upper_fork, divide_fork]


def envelope(axis, x, y, datum, fabric, reach, cap):
    """Intersect the 2-D fronts reached at each rising absolute material horizon.

    Each graded station contributes an anisotropic retreat front. Taking their
    lower envelope permits fronts from different grades and paths to meet.
    """
    rows, cols = x.shape
    cut = cap.copy()
    stations = reach.stations()
    sample_xy = reach.path(stations)
    stage = reach.stage(stations)
    bank_width = reach.width(stations)
    retreat_scale = reach.retreat(stations)
    strike, across, bench_retreat, scarp_retreat = fabric
    for (sx, sy), base, bank, scale in zip(sample_xy, stage, bank_width, retreat_scale):
        cx = int(round((sx-axis[0])/PITCH))
        cy = int(round((sy-axis[0])/PITCH))
        patch_r = 32  # 1,600 m covers this provisional retreat range
        patch = np.s_[max(0,cy-patch_r):min(rows,cy+patch_r+1),
                      max(0,cx-patch_r):min(cols,cx+patch_r+1)]
        dx, dy = x[patch]-sx, y[patch]-sy
        angle = 0.56 + .20*np.sin((sx+0.68*sy)/1180.)
        through = dx*np.cos(angle) + dy*np.sin(angle)
        cross = -dx*np.sin(angle) + dy*np.cos(angle)
        radius = np.hypot(.88*through, 1.07*cross)
        source_datum = datum[np.clip(cy,0,rows-1),np.clip(cx,0,cols-1)]
        base_run = np.interp(base-source_datum, LEVEL_GRID, RETREAT_GRID)
        run = np.maximum(0., radius-bank) / scale
        # Weak strata take the largest differential retreat. The harder beds
        # remain narrow and expose daylight sidewalls on either slope aspect.
        rough_grade = np.interp(base_run+run, RETREAT_GRID, LEVEL_GRID)
        weak = smoothstep((rough_grade-365.)/145.) * smoothstep((665.-rough_grade)/150.)
        upper = smoothstep((rough_grade-590.)/140.) * smoothstep((935.-rough_grade)/110.)
        resistance = 1. + weak*(bench_retreat[patch]-1.) + upper*(scarp_retreat[patch]-1.)
        low = 0.075*np.sin((strike[patch]+across[patch]*.23)/440.)*smoothstep(run/210.)
        effective = base_run + run/(resistance+low)
        layer = np.interp(effective, RETREAT_GRID, LEVEL_GRID)
        front = np.maximum(base, layer + datum[patch])
        np.minimum(cut[patch], front, out=cut[patch])
    return cut


def make_target(axis, baseline, floor):
    x, y = np.meshgrid(axis, axis)
    datum, fabric = rock_fields(x, y)
    cap = cap_surface(x, y, datum)
    graph = build_graph(axis, floor, baseline)
    target = cap.copy()
    process = np.zeros(target.shape, np.uint8)
    source_reach = np.zeros(target.shape, np.uint8)
    primary_only = cap.copy()
    for index, reach in enumerate(graph, 1):
        cut = envelope(axis, x, y, datum, fabric, reach, cap)
        winner = cut < target
        process[winner] = reach.process
        source_reach[winner] = index
        np.minimum(target, cut, out=target)
        if reach.process <= 2:
            np.minimum(primary_only, cut, out=primary_only)
    shoulder = target - datum
    material = (np.searchsorted(MATERIAL_BOUNDARIES, shoulder, side='right') + 1).astype(np.uint8)
    material[floor] = 0
    adjacent_floor = maximum_filter(np.where(floor, baseline, -np.inf), size=3)
    guarded = ~floor & (target < adjacent_floor + 0.001)
    target[guarded] = (adjacent_floor + 0.001)[guarded]
    target[floor] = baseline[floor]
    primary_only[floor] = baseline[floor]
    # The exact floor is spliced only in this reference target. The integrator
    # uses it as an explicit control inside the joint numerical fit.
    return dict(target_height_m=target, material=material, process=process,
                source_reach=source_reach, material_datum_m=datum,
                cap_surface_m=cap, primary_only_height_m=primary_only,
                bank_guard=guarded), graph


def slope(z):
    gy, gx = np.gradient(z, PITCH)
    return np.degrees(np.arctan(np.hypot(gx, gy)))


def stats(axis, baseline, floor, domain, layers, graph):
    target = layers['target_height_m']
    core = (np.abs(axis[:, None]) <= 4000) & (np.abs(axis[None, :]) <= 4000)
    receivers, _ = _d8_receivers(target, domain, PITCH)
    sinks = np.flatnonzero((receivers < 0) & domain.ravel())
    yx = np.column_stack(np.unravel_index(sinks, target.shape))
    core_sinks = yx[core[tuple(yx.T)]]
    floor_exits = floor.ravel() & (receivers >= 0) & ~floor.ravel()[np.maximum(receivers, 0)]
    primary_cut = layers['primary_only_height_m'] - target
    difference = target - baseline
    by_reach = []
    for index, reach in enumerate(graph, 1):
        chosen = (layers['source_reach'] == index) & ~floor & core
        relief = float(np.percentile(primary_cut[chosen], 90)) if chosen.any() else None
        by_reach.append(dict(**reach.record(), effective_cells=int(chosen.sum()),
                             primary_only_cut_p90_m=relief))
    return dict(grid_shape=list(target.shape), pitch_m=PITCH, physical_span_m=2*OUTER,
                exact_floor_samples=int(floor.sum()), floor_bit_exact=bool(np.array_equal(
                    target[floor], baseline[floor])), raw_floor_exits=int(floor_exits.sum()),
                raw_target_terminal_count=int(len(sinks)), core_target_terminal_count=int(len(core_sinks)),
                core_terminal_xy_m=axis[core_sinks[:, ::-1]].tolist(),
                target_bank_guard_samples=int(layers['bank_guard'].sum()),
                core_native_cells=int(core.sum()),
                material_cells={name:int(((layers['material'] == idx) & core).sum())
                                for idx,name in enumerate(MATERIALS)},
                process_cells={name:int(((layers['process'] == idx) & core & ~floor).sum())
                               for idx,name in enumerate(PROCESSES)},
                core_baseline_slope_p50_p90_p99_deg=np.percentile(slope(baseline)[core], [50,90,99]).tolist(),
                core_target_slope_p50_p90_p99_deg=np.percentile(slope(target)[core], [50,90,99]).tolist(),
                core_baseline_delta_min_m=float(difference[core].min()),
                core_baseline_delta_max_m=float(difference[core].max()),
                core_lateral_cut_max_m=float(primary_cut[core].max()),
                core_lateral_cut_cells_over_50m=int((core & (primary_cut > 50.)).sum()), reaches=by_reach)


def hillshade(z):
    gy, gx = np.gradient(z, PITCH)
    ambient = 0.47
    length = np.sqrt(1. + gx**2 + gy**2)
    light = np.clip((0.64*gx + 0.43*gy + 0.63)/length, 0., 1.)
    tones = np.array([[132,139,104], [166,154,121], [184,163,124], [204,185,145],
                      [216,204,168]])
    anchors = [0., 200., 520., 790., 970.]
    color = np.stack([np.interp(z, anchors, tones[:, k]) for k in range(3)], axis=-1)
    return np.clip(color * (ambient + 0.83*light[..., None]), 0, 255).astype(np.uint8)


def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',size)


def render(axis, baseline, floor, layers, out):
    target = layers['target_height_m']
    keep = np.abs(axis) <= CROP
    crop = np.ix_(keep,keep)
    size = 530
    lefts = (24, 578, 1132)
    plan = Image.new('RGB',(1686, 710),'#f5f2e8')
    draw = ImageDraw.Draw(plan)
    draw.text((24,18),'Manufactured canyon / mesa detail target',font=font(29),fill='#252822')
    draw.text((24,58),'Native 50 m cells | 8.7 km view | identical light and height colors',font=font(17),fill='#494a40')
    palette = np.array([[211,204,185], [76,105,91], [119,143,99], [193,122,75],
                        [160,85,76], [117,109,147]], dtype=np.uint8)
    proc = palette[layers['process']]
    proc[floor] = (73,77,76)
    prepared = [hillshade(baseline), hillshade(target), proc]
    for x0, title, img in zip(lefts, ('Coupled baseline','Layered detail target','Dominant front'), prepared):
        draw.text((x0,91),title,font=font(20),fill='#252822')
        image = Image.fromarray(img[crop]).resize((size,size),Image.Resampling.BILINEAR)
        plan.paste(image,(x0,121))
        xbar, ybar = x0+22, 630
        draw.line((xbar,ybar,xbar+size*1000./(2*CROP),ybar),fill='#252822',width=4)
        draw.text((xbar,ybar-23),'1 km',font=font(14),fill='#252822')
    legend = [('Exact floor',(73,77,76))]+[(name.capitalize(),tuple(palette[idx]))
        for idx,name in enumerate(PROCESSES) if idx>0]
    for idx,(label,color) in enumerate(legend):
        x0=24+235*idx
        draw.rectangle((x0,674,x0+16,688),fill=color)
        draw.text((x0+22,669),label,font=font(15),fill='#252822')
    plan.save(out/'CANYON-PLAN.png')

    image = Image.new('RGB',(1180, 859),'#f5f2e8')
    draw = ImageDraw.Draw(image)
    draw.text((28,15),'Canyon profiles',font=font(29),fill='#252822')
    draw.text((28,56),'Cross sections at fixed fixture coordinates | 1.6× vertical exaggeration',font=font(16),fill='#494a40')
    draw.line((766,52,800,52),fill='#777875',width=3)
    draw.text((810,41),'Baseline',font=font(15),fill='#252822')
    draw.line((938,52,972,52),fill='#a14f26',width=3)
    draw.text((982,41),'Target',font=font(15),fill='#252822')
    for n,station in enumerate(SECTIONS_M):
        row = int(np.argmin(np.abs(axis-station)))
        xs = axis[keep]
        x0,x1 = 80,1145
        y0 = 102+248*n
        scale=196./1000.
        draw.text((x0,y0),f'Fixture y {axis[row]/1000:+.2f} km',font=font(17),fill='#252822')
        for h in [0,250,500,750,1000]:
            p=y0+22+(1000-h)*scale
            draw.line((x0,p,x1,p),fill='#d8d3c5',width=1)
            draw.text((24,p-8),str(h),font=font(13),fill='#494a40')
        xp=x0+(xs+CROP)*(x1-x0)/(2*CROP)
        for name,color in ((baseline,'#777875'), (target,'#a14f26')):
            yp=y0+22+(1000-name[row,keep])*scale
            draw.line(list(zip(xp,yp)),fill=color,width=3)
        for station_x in [-4,-2,0,2,4]:
            px=x0+(station_x*1000+CROP)*(x1-x0)/(2*CROP)
            draw.text((px-13,y0+222),f'{station_x:+d}',font=font(13),fill='#494a40')
    draw.text((1006,831),'Fixture x (km)',font=font(13),fill='#494a40')
    image.save(out/'CANYON-PROFILES.png')


def pin(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    return dict(path=str(path), **file_identity(path))


def main(args):
    declaration = declared.record()['declaration']
    assert declaration['no_world_region'] and declaration['kind']=='manufactured_fixture'
    storage = Path(os.environ['CEAROI_PRODUCTION_ROUND']).parent
    evidence = args.root/'ChatGPT/world_model/evidence'
    baseline_path = storage/'cp101/sizes_r2/out/canyon_mesa-4000.npz'
    refs = storage/'rb55/plateauadmit_r1/out'
    pins = {
        'baseline_arrays': pin(baseline_path),
        'baseline_fixture_rules': pin(storage/'cp101/sizes_r2/out/producer/fixtures.py'),
        'baseline_relationship_solver': pin(storage/'cp101/sizes_r2/out/producer/relationships.py'),
        'baseline_optimizer': pin(storage/'cp101/sizes_r2/out/producer/coupled_landform.py'),
        'solution_report': pin(storage/'cp101/sizes_r2/out/ORDERED.json'),
        'wollemi_role_contract': pin(refs/'wollemi/USE_CONTRACT.json'),
        'grand_mesa_role_contract': pin(refs/'grand_mesa/USE_CONTRACT.json'),
        'flat_tops_role_contract': pin(refs/'flat_tops/USE_CONTRACT.json'),
        'fv32_method': pin(evidence/'fv32/METHOD.md'),
        'fv32_visual_comparison': pin(evidence/'fv32/map_r3/out/F3-fork-v5-shaded-relief.png'),
        'prior_canyon_diagnosis': pin(evidence/'cs94/REPORT.md'),
        'worker': pin(Path(__file__).resolve()),
    }
    with np.load(baseline_path) as saved:
        baseline, axis, floor, role, domain, fixed = [saved[key] for key in
            ('height_m', 'axis_m', 'floor', 'role', 'domain', 'fixed')]
        np.testing.assert_array_equal(saved['floor_stage_m'][floor],baseline[floor])
    np.testing.assert_array_equal(np.diff(axis), PITCH)
    layers, graph = make_target(axis, baseline, floor)
    measurements = stats(axis, baseline, floor, domain, layers, graph)
    assert measurements['floor_bit_exact']
    assert measurements['raw_floor_exits'] == 0
    assert measurements['core_lateral_cut_cells_over_50m'] > 0
    assert sum(measurements['material_cells'].values()) == measurements['core_native_cells']
    assert np.isfinite(layers['target_height_m']).all()
    role_key = np.array(MATERIALS)
    process_key = np.array(PROCESSES)
    np.savez_compressed(args.out/'CANYON-TARGET.npz', axis_m=axis, baseline_height_m=baseline,
                       floor=floor, domain=domain, baseline_role=role, baseline_fixed=fixed,
                       material_labels=role_key, process_labels=process_key, **layers)
    keep = np.abs(axis) <= CROP
    header = 'y_m,x_m,baseline_height_m,target_height_m'
    profiles = []
    for section in SECTIONS_M:
        row = np.argmin(np.abs(axis-section))
        profiles.append(np.column_stack((np.full(keep.sum(),axis[row]),axis[keep],
                       baseline[row,keep],layers['target_height_m'][row,keep])))
    np.savetxt(args.out/'CANYON-PROFILES.csv',np.vstack(profiles),delimiter=',',header=header,comments='')
    render(axis, baseline, floor, layers, args.out)
    report = dict(status='MANUFACTURED_DETAIL_TARGET', terrain_acceptance=False, world_cells=0,
                  author_layouts=0, method='Grade- and material-ordered 2-D retreat fronts with an explicit nested tributary graph',
                  measurements=measurements, inputs=pins,
                  outputs={name:pin(args.out/name) for name in ('CANYON-TARGET.npz','CANYON-PLAN.png',
                           'CANYON-PROFILES.png','CANYON-PROFILES.csv')},
                  parameters=dict(horizon_height_m=STRATA.tolist(),horizon_retreat_m=RETREAT.tolist()),
                  source_use=dict(wollemi='broad cap/exterior-margin/receiving slope relation',
                    grand_mesa_and_flat_tops='independent broad weak bench and receiving slope relation',
                    fv32='native scale and linked bedrock/relief precedent, no terrain or numerical transfer',
                    earth_height_samples=0, earth_metric_fits=0, earth_geometry_copies=0),
                  revision='Clamped side-reach curves round angular internal bends. The weak horizon and folded cap have stronger spatial variation. The material mask covers all cells.',
                  limitations=['Provisional analytical geometry. The target keeps the exact fixed floor.',
                    'The cap and dry terrain are fitting objectives. Dry raw terminals are a target diagnosis.',
                    'No joint fit, cross-crop equivalence, fine-scale reference qualification or F3 review is claimed.'],
                  numpy=np.__version__, scipy=scipy.__version__, python=sys.version)
    (args.out/'CANYON-TARGET.json').write_text(json.dumps(report, indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in measurements.items() if k not in ('reaches','core_terminal_xy_m')},indent=2))


if __name__ == '__main__':
    dispatch(main)

