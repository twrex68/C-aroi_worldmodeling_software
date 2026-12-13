"""Bounded geomorphic height objective for the manufactured cp101 alpine case."""
from dataclasses import asdict, dataclass
import importlib.metadata
import json
import platform
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

from world_model.district_descriptors import _d8_receivers
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


PITCH = 50.
STORE = Path('F:/LP-terrain/ChatGPT/world_model/evidence')
BASE = STORE / 'cp101/sizes_r2/out/sharp_alpine-4000.npz'
BASE_SHA = '6dfc744f83d47ac4c4eb62d4ca181acb7b9d3f81f40a4522d04e74dda48ecfce'


@dataclass(frozen=True)
class Reach:
    name: str
    control_xy_m: tuple
    head_width_m: float
    toe_width_m: float
    depth_m: float
    asymmetry: float
    talus_m: float = 0.
    bowl: bool = False


# Synthetic chart metres in upstream-to-downstream order. The widths are shape
# parameters for their respective footprints, not wall-to-wall measurements.
REACHES = (
    Reach('west lower', ((-3060,-3520),(-2190,-3250),(-1280,-3590),(-420,-3710)), 410,185,147,-.31,21),
    Reach('west middle', ((-2810,-1880),(-2270,-2200),(-1530,-1970),(-910,-1790),(-100,-1830)), 530,140,225,.34,29,True),
    Reach('west junction', ((-2540,10),(-2050,-215),(-1510,90),(-860,-85),(140,-540)), 310,150,132,.20,13),
    Reach('west arm', ((-3030,1920),(-2530,1670),(-2130,2010),(-1540,1610),(-900,1490)), 510,125,186,-.32,26,True),
    Reach('west head', ((-2730,4040),(-2450,3830),(-1930,3750),(-1850,3440)), 420,155,127,-.28,14,True),
    Reach('east lower', ((2460,-3650),(2160,-3270),(1710,-3070),(850,-3250),(-130,-3100)), 340,175,135,-.34,18),
    Reach('east middle', ((2580,-1420),(2220,-1190),(1740,-1290),(1300,-1140),(590,-1020)), 485,138,177,.25,22),
    Reach('east junction', ((2950,1150),(2400,740),(1900,560),(1250,670),(550,460)), 470,170,214,-.26,34,True),
    Reach('east arm', ((3020,3090),(2650,2880),(2370,3010),(1840,2750),(1450,2520)), 360,130,155,.29,17),
    Reach('east head', ((2610,4630),(2260,4490),(2150,4140),(2210,3710)), 500,175,150,.32,15,True),
    Reach('inner west', ((80,3020),(-355,2980),(-700,3140),(-1460,3030)), 275,90,131,.30,10),
    Reach('inner east', ((360,2370),(690,2190),(840,2420),(1290,2350)), 245,110,100,-.40,9),
    Reach('outer west', ((-3330,460),(-3700,430),(-4230,710),(-5550,880)), 530,260,113,.22),
    Reach('outer east', ((3110,-1910),(3550,-1710),(4080,-1980),(5640,-1920)), 490,210,122,-.35)
)
FEEDERS = (
    Reach('west lower branch', ((-2120,-2690),(-1675,-3010),(-1370,-3590)), 195,105,55,.25),
    Reach('west middle branch', ((-2170,-1150),(-1880,-1430),(-1530,-1970)), 235,100,73,-.30),
    Reach('west junction branch', ((-1520,800),(-1170,520),(-950,-30)), 140,95,47,-.30),
    Reach('west arm branch', ((-2580,2540),(-2320,2310),(-2130,2010)), 190,85,65,.25),
    Reach('east lower branch', ((2240,-2535),(1975,-2790),(1710,-3070)), 180,100,57,-.18),
    Reach('east middle branch', ((2270,-2070),(1990,-1730),(1740,-1290)), 180,90,68,.22),
    Reach('east junction branch', ((2220,1630),(2090,1180),(1900,560)), 200,110,73,-.23),
    Reach('east arm branch', ((2695,3550),(2480,3370),(2370,3010)), 160,95,50,-.18),
    Reach('inner branch', ((600,3420),(680,3000),(840,2420)), 150,90,52,.26)
)

# Centre, major and minor scale, strike, and relief of finite inferred rock
# packets. Local packet curvature breaks up discontinuities between faces.
PACKETS = (
    (-2320,-2870,730,320,35,39),(-1710,-2550,570,300,-9,25),
    (-2390,-1410,645,300,-34,40),(-1380,-870,660,310,16,28),
    (-2250,670,690,305,30,52),(-1940,1120,520,260,-8,29),
    (-2530,2590,690,300,37,41),(-2230,3170,540,260,-17,24),
    (-3650,1270,950,420,8,47),(-3760,-1510,710,440,-29,24),
    (1860,-2560,780,400,-34,46),(1140,-2080,510,295,17,24),
    (2110,-800,790,350,-36,44),(1740,-60,630,290,-18,31),
    (2260,1400,730,330,21,45),(2780,1940,670,320,-31,29),
    (2500,3410,680,340,-11,53),(2980,3890,600,290,19,34),
    (3890,565,785,375,-20,38),(3910,-3220,680,310,16,32),
    (-450,2410,670,370,-34,28),(510,2750,690,255,28,43),
    (270,3570,660,285,61,36),(-850,3890,690,310,-25,34)
)


def smoothstep(values):
    s = np.clip(values,0.,1.)
    return s*s*(3.-2.*s)


def curve_coordinates(controls, points):
    lengths = np.r_[0., np.cumsum(np.linalg.norm(np.diff(controls,axis=0),axis=1))]
    steps = np.linspace(0., lengths[-1], 1+int(np.ceil(lengths[-1]/25.)))
    path = PchipInterpolator(lengths, controls, axis=0)(steps)
    index = cKDTree(path).query(points,workers=1)[1]
    best = np.full(len(points), np.inf)
    along = np.zeros(len(points))
    side = np.zeros(len(points))
    # Select the closest point on the adjacent curve intervals. Retain the
    # signed transverse offset and extrapolate only at the two end tangents.
    for offset in (-1, 0):
        first = np.clip(index+offset, 0, len(steps)-2)
        segment = path[first+1]-path[first]
        delta = points-path[first]
        t = np.einsum('ij,ij->i',delta,segment)/np.einsum('ij,ij->i',segment,segment)
        bounded = np.clip(t,0.,1.)
        d2 = np.sum((delta-bounded[:,None]*segment)**2,axis=1)
        take = d2 < best
        best[take] = d2[take]
        external = ((first==0)&(t<0.)) | ((first==len(steps)-2)&(t>1.))
        station = np.where(external,t,bounded)
        along[take] = (steps[first]+station*(steps[first+1]-steps[first]))[take]/lengths[-1]
        cross = (segment[:,0]*delta[:,1]-segment[:,1]*delta[:,0])/np.linalg.norm(segment,axis=1)
        # The nearest point can be a segment end. There the perpendicular
        # distance alone understates separation and makes lengthwise scratches.
        radial_distance = np.linalg.norm(delta-station[:,None]*segment,axis=1)
        side[take] = np.copysign(radial_distance,cross)[take]
    return along,side,steps/lengths[-1],path


def carve_reach(reach, points, chart, z, floor_points=None):
    controls = np.asarray(reach.control_xy_m,dtype=float)
    if floor_points is not None:
        # The configured toe locates the fan. The incision may run past it to
        # join the actual trough along a short native connector.
        nearest = floor_points[np.argmin(np.linalg.norm(floor_points-controls[-1],axis=1))]
        if np.linalg.norm(nearest-controls[-1])>PITCH:
            controls = np.vstack((controls,nearest))
    u,side,path_u,path = curve_coordinates(controls,points)
    t = np.clip(u,0.,1.)
    peak = .31 if reach.bowl else .43
    station = [0.,peak,.68,.86,1.]
    widths = [reach.head_width_m*.54,reach.head_width_m,
              .52*reach.head_width_m+.48*reach.toe_width_m,reach.toe_width_m,reach.toe_width_m*.80]
    width = PchipInterpolator(station,widths)(t)
    # Unequal sides describe an uneven transverse bedrock section. The opening
    # has a broad upper hollow and narrow exit. A short lower taper joins the toe.
    width *= 1.+reach.asymmetry*np.tanh(side/np.maximum(70.,.55*width))
    depth = PchipInterpolator(station,[0.,1.,.81,.45,0.])(path_u)*reach.depth_m
    if floor_points is not None:
        heights = map_coordinates(z,((path[:,1]-chart[0])/PITCH,(path[:,0]-chart[0])/PITCH),
                                  order=1,mode='nearest')
        # Establish a graded retreat allowance through the entire lower reach.
        # The maximum cut that can disappear at the next station comes from
        # available ground fall. Depth starts at 0 at the protected junction.
        # This is a construction bound for the centreline target, not a repair
        # of the output DEM or a claim about native routes on its cut flanks.
        fall = np.maximum(0.,np.diff(-gaussian_filter(heights,.85)))
        for index in range(len(depth)-2,-1,-1):
            depth[index] = min(depth[index], depth[index+1]+.88*fall[index])
    envelope = np.interp(t,path_u,depth)
    cross = np.abs(side)/width
    cut = envelope*np.exp(-cross**(2.5 if reach.bowl else 1.8))
    # A bounded fan spreads from the lower throat. Outer convex sides are
    # eroded less than the central hollow, with the shoulder tapering into rock.
    fan_width = reach.toe_width_m*(.8+1.4*smoothstep((u-.71)/.36))
    lobe = np.copysign(.70,reach.asymmetry)*fan_width
    fan = reach.talus_m*np.exp(-.5*((u-.89)/.13)**2-.5*((side-lobe)/fan_width)**2)
    fan *= smoothstep((np.abs(side)-25.)/(.50*fan_width))
    shoulder = cut*.26*cross**2
    return cut,fan,shoulder


def rock_packets(x, y):
    bedrock = np.zeros_like(x)
    material = np.zeros_like(x)
    escarp = np.zeros_like(x)
    for x0,y0,long,wide,strike,relief in PACKETS:
        theta = np.deg2rad(strike)
        along = ((x-x0)*np.cos(theta)+(y-y0)*np.sin(theta))/long
        across = (-(x-x0)*np.sin(theta)+(y-y0)*np.cos(theta))/wide
        curved = across + .23*along**2 + .16*along
        footprint = np.exp(-.82*along**4-.85*across**4)
        western_face = np.tanh((curved+.21)/.24)
        eastern_recess = np.exp(-((curved-.58)/.38)**2)
        breakline = western_face-.46*eastern_recess
        bedrock += relief*footprint*(.71*breakline+.29*np.exp(-.80*along**2))
        material = np.maximum(material,footprint)
        escarp = np.maximum(escarp,footprint*np.exp(-((curved+.21)/.35)**2))
    return bedrock,material,escarp


def construct(z, axis, floor, crest):
    x,y = np.meshgrid(axis,axis)
    points = np.column_stack((x.ravel(),y.ravel()))
    floor_points = points[floor.ravel()]
    main = np.zeros(z.size)
    bowl = np.zeros(z.size)
    secondary = np.zeros(z.size)
    toe = np.zeros(z.size)
    shoulder = np.zeros(z.size)
    for reach in REACHES:
        outlet = floor_points if reach.talus_m>0. else None
        cut,fan,remnant = carve_reach(reach,points,axis,z,outlet)
        dominant = bowl if reach.bowl else main
        np.maximum(dominant,cut,out=dominant)
        np.maximum(toe,fan,out=toe)
        np.maximum(shoulder,remnant,out=shoulder)
    for reach in FEEDERS:
        cut,_,_ = carve_reach(reach,points,axis,z)
        np.maximum(secondary,cut,out=secondary)
    main,bowl,secondary,toe,shoulder = [v.reshape(z.shape) for v in (main,bowl,secondary,toe,shoulder)]
    trunk_cut = np.hypot(main,bowl)
    cut = np.hypot(trunk_cut,secondary)
    rock,material,escarp = rock_packets(x,y)

    # Finite construction reach. Exact protected samples follow from the
    # mobility being zero at those samples, including the chart's outer edge.
    floor_distance = distance_transform_edt(~floor)*PITCH
    crest_distance = distance_transform_edt(~crest)*PITCH
    edge_clearance = np.minimum(axis[-1]-np.abs(x),axis[-1]-np.abs(y))
    mobility = (smoothstep(floor_distance/240.)*smoothstep(crest_distance/290.)*
                smoothstep(edge_clearance/800.))
    # Rock ledges have lower exposure inside deep hollows and at toe deposits.
    exposed = (1.-.58*smoothstep(cut/180.))*(1.-.46*smoothstep(toe/23.))
    rock *= exposed
    slope = np.hypot(*np.gradient(gaussian_filter(z,2.),PITCH))
    # Preserve the major corridor where the local floor and the baseline wall
    # stand close vertically. This is a geometry-dependent mobility term.
    nearest = distance_transform_edt(~floor,return_distances=False,return_indices=True)
    above_floor = np.maximum(0.,z-z[tuple(nearest)])
    relief_mobility = smoothstep(above_floor/135.)
    cut *= relief_mobility
    delta = mobility*(rock+shoulder+toe-cut)
    changed = z+delta
    parts = {
        'hollow_cut_m': -mobility*main*relief_mobility,
        'cirque_cut_m': -mobility*bowl*relief_mobility,
        'feeder_cut_m': -mobility*secondary*relief_mobility,
        'combined_incision_m': -mobility*cut,
        'bedrock_relief_m': mobility*rock,
        'talus_deposition_m': mobility*toe,
        'shoulder_remnant_m': mobility*shoulder,
        'rock_exposure_index': material*exposed,
        'escarpment_index': escarp,
        'mobility': mobility
    }
    role = np.full(z.shape,'background-slope',dtype='U24')
    role[(material>.22)&(slope>.12)&(mobility>.07)] = 'bedrock-flank'
    role[(escarp>.47)&(slope>.16)&(mobility>.16)] = 'bedrock-ledge'
    role[(mobility*shoulder>8.)&(mobility*cut<56.)] = 'spur-shoulder'
    role[mobility*cut>31.] = 'flank-hollow'
    role[(mobility*bowl*relief_mobility>54.)&(bowl>main)&(bowl>secondary)] = 'cirque-head'
    role[(mobility*secondary*relief_mobility>26.)&(secondary>trunk_cut)] = 'hollow-feeder'
    role[(mobility*toe>5.5)&(mobility*cut<41.)] = 'talus-toe'
    role[crest] = 'fixed-divide'
    role[floor] = 'fixed-trough'
    return changed,role,parts


def measurements(z, domain, floor, outlet):
    receivers,_ = _d8_receivers(z,domain,PITCH)
    received = np.maximum(receivers,0)
    # A strict downhill ordering allows single-pass evaluation of terminal IDs.
    terminals = np.arange(z.size)
    is_terminal = receivers < 0
    for cell in np.argsort(z.ravel(),kind='stable'):
        if not is_terminal[cell]:
            terminals[cell] = terminals[receivers[cell]]
    floor_leaks = floor.ravel() & ~is_terminal & ~floor.ravel()[received]
    y,x = np.gradient(z,PITCH)
    slope = np.degrees(np.arctan(np.hypot(x,y)))
    core = np.s_[40:-40,40:-40]
    return {
        'terminals': np.flatnonzero(is_terminal&domain.ravel()).tolist(),
        'main_outlet_cells': int(np.count_nonzero(domain.ravel()&(terminals==outlet))),
        'floor_leak_cells': int(floor_leaks.sum()),
        'core_slope_p50_p90_max_deg': np.percentile(slope[core],[50,90,100]).tolist(),
        'core_highpass_rms_m_sigma150': float(np.std((z-gaussian_filter(z,3.))[core])),
        'core_highpass_rms_m_sigma400': float(np.std((z-gaussian_filter(z,8.))[core]))
    }


def relation_measurements(data, z):
    from scipy.sparse import csr_matrix

    upper = data['relation_upper']
    relation = csr_matrix((data['relation_data'],data['relation_indices'],data['relation_indptr']),
                          shape=(len(upper),z.size))
    conflict = relation @ z.ravel() - upper
    return {'count_over_1e_5_m': int(np.count_nonzero(conflict>1.e-5)),
            'worst_violation_m': float(np.max(np.maximum(conflict,0.)))}


def colors(z, light):
    gy,gx = np.gradient(z,PITCH)
    lx,ly,lz = light
    illumination = (lx*gx+ly*gy+lz)/np.sqrt(1+gx*gx+gy*gy)
    brightness = np.clip(1.+.64*(illumination-lz),.58,1.27)
    stops = [0,80,200,330,500,675,900,1400]
    palette = np.array([[190,188,154],[169,170,138],[146,153,125],[143,143,124],
                        [160,154,138],[187,179,160],[218,211,191],[238,235,223]])
    rgb = np.stack([np.interp(z,stops,palette[:,k]) for k in range(3)],axis=2)
    return np.uint8(np.clip(rgb*brightness[:,:,None],0,255))


def plan_panels(path, z, target, axis):
    canvas = Image.new('RGB',(1475,1425),'#f8f9f9')
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28)
    label = ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    note = ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    draw.text((28,18),'Manufactured alpine fixture | Native 50 m terrain detail objective',font=title,fill='#14222b')
    draw.text((28,57),'8 km core of 12 km model domain  |  north up  |  same light and elevation palette in each pair',
              font=note,fill='#445766')
    crop = (axis>=-4000.) & (axis<=4000.)
    for row,lighting in enumerate(((.42,.57,.70),(-.60,.35,.72))):
        for col,source in enumerate((z,target)):
            xpos = 28+col*720
            ypos = 91+row*655
            heading = ('Saved baseline' if col==0 else 'Detail target')+(' | F3 comparison light' if row==0 else ' | opposing light')
            draw.text((xpos,ypos),heading,font=label,fill='#14222b')
            plot = colors(source,lighting)[np.ix_(crop,crop)][::-1]
            canvas.paste(Image.fromarray(plot).resize((602,602),Image.Resampling.BILINEAR),(xpos,ypos+28))
            draw.line([(xpos+19,ypos+601),(xpos+94,ypos+601)],fill='white',width=4)
            draw.text((xpos+18,ypos+576),'1 km',font=note,fill='white',stroke_width=1,stroke_fill='#334047')
    canvas.save(path)


def profiles(path, z, target, axis, floor, crest):
    canvas = Image.new('RGB',(1280,1020),'#f8f9f9')
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28)
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    draw.text((25,20),'Matched cross-sections through the manufactured alpine fixture',font=title,fill='#14222b')
    draw.text((25,59),'Native 50 m ground samples  |  common horizontal and vertical scales',
              font=font,fill='#445766')
    draw.text((25,89),'Saved baseline (gray)    Detail target (navy)    Fixed floors and original crest heights (gold)',
              font=font,fill='#445766')
    sections = ((False,-1700),(False,2750),(True,-1550),(True,1940))
    for number, (along_flank,station) in enumerate(sections):
        row = int(np.argmin(np.abs(axis-station)))
        trim = np.abs(axis)<=4000.
        left = 88
        top = 125+220*number
        scale_x = lambda v: left+(v+4000.)*1120/8000.
        scale_z = lambda v: top+180-v*145/1300.
        label = ('S to N flank at fixture easting' if along_flank else 'W to E across fixture at northing')
        draw.text((left,top),f'{label} {axis[row]/1000:+.2f} km',font=font,fill='#14222b')
        for height in (0,400,800,1200):
            yy = scale_z(height)
            draw.line([(left,yy),(left+1120,yy)], fill='#d3dce0',width=1)
            draw.text((12,yy-9),f'{height} m',font=font,fill='#445766')
        for distance in (-4000,-2000,0,2000,4000):
            xx = scale_x(distance)
            draw.line([(xx,top+36),(xx,top+180)],fill='#d3dce0',width=1)
            draw.text((xx-10,top+187),str(distance//1000),font=font,fill='#445766')
        base_plot,new_plot = (z.T,target.T) if along_flank else (z,target)
        for source,ink,width in ((base_plot,'#858992',2),(new_plot,'#265883',3)):
            draw.line(list(zip(scale_x(axis[trim]),scale_z(source[row,trim]))),fill=ink,width=width)
        masks = (floor|crest).T if along_flank else (floor|crest)
        controls = masks[row]&trim
        for xx,yy in zip(scale_x(axis[controls]),scale_z(base_plot[row,controls])):
            draw.ellipse((xx-2,yy-2,xx+2,yy+2),fill='#cb8b25')
    canvas.save(path)


def main(a):
    assert declared.record()['declaration']['no_world_region'] is True
    base_id = file_identity(BASE)
    assert base_id['sha256']==BASE_SHA, base_id
    with np.load(BASE,allow_pickle=False) as data:
        z,axis,floor,role,fixed,domain = [data[k] for k in
                                        ('height_m','axis_m','floor','role','fixed','domain')]
        outlet = int(np.ravel_multi_index(data['declared_outlet'],z.shape))
        crest = role=='ridge'
        assert z.shape==(241,241) and np.all(domain) and np.all(np.diff(axis)==PITCH)
        assert np.array_equal(fixed,floor|crest)
        target,detail_role,parts = construct(z,axis,floor,crest)
        assert np.isfinite(target).all()
        assert np.array_equal(target[fixed],z[fixed])
        base_stats = measurements(z,domain,floor,outlet)
        target_stats = measurements(target,domain,floor,outlet)
        base_stats['relationship_residual'] = relation_measurements(data,z)
        target_stats['relationship_residual'] = relation_measurements(data,target)
    np.savez_compressed(a.out/'ALPINE-DETAIL-TARGET.npz',target_height_m=target,
                        baseline_height_m=z,delta_height_m=target-z,axis_m=axis,domain=domain,
                        floor=floor,crest=crest,fixed=fixed,role=role,detail_role=detail_role,
                        declared_outlet=np.asarray(np.unravel_index(outlet,z.shape)),
                        _meta='ad107 synthetic target. Native 50 m. Controls from cp101 sharp_alpine-4000.',
                        **parts)
    with np.load(a.out/'ALPINE-DETAIL-TARGET.npz',allow_pickle=False) as retained:
        assert np.array_equal(retained['target_height_m'],target)
        assert np.array_equal(retained['target_height_m'][fixed],z[fixed])
    plan_panels(a.out/'PLAN-COMPARISON.png',z,target,axis)
    profiles(a.out/'PROFILE-COMPARISON.png',z,target,axis,floor,crest)
    files = {
        'saved_fixture': BASE,
        'fixture_producer': STORE/'cp101/sizes_r2/out/producer/fixtures.py',
        'fixture_relations': STORE/'cp101/sizes_r2/out/producer/relationships.py',
        'fixture_coupled_solver': STORE/'cp101/sizes_r2/out/producer/coupled_landform.py',
        'visual_relative_admission': STORE/'fr93/admit_r1/out/LOCAL_VISUAL_ADMISSION.json',
        'visual_relative_plate': STORE/'fs97/sections_r2/out/LOCAL-SECTIONS.png',
        'f3_comparison_image': a.root/'ChatGPT/world_model/evidence/fv32/map_r3/out/F3-fork-v5-shaded-relief.png',
        'f3_relief_process': a.root/'ChatGPT/world_model/evidence/fv32/relief.py',
        'f3_form_process': a.root/'ChatGPT/world_model/evidence/fv31/form.py',
        'producer': Path(__file__)
    }
    report = {
        'status': 'UNCONSTRAINED_DETAIL_TARGET_FOR_INTEGRATOR',
        'world_cells': 0,
        'author_layouts': 0,
        'declared_outlet_yx': list(np.unravel_index(outlet,z.shape)),
        'shape_yx': list(z.shape),
        'posting_m': PITCH,
        'physical_span_m': float(axis[-1]-axis[0]),
        'comparison_core_span_m': 8000,
        'floor_exact_cells': int(floor.sum()),
        'ridge_exact_cells': int(crest.sum()),
        'baseline': base_stats,
        'target': target_stats,
        'target_delta_min_max_m': [float((target-z).min()),float((target-z).max())],
        'target_delta_rms_m': float(np.std(target-z)),
        'role_counts': dict(zip(*[list(v) for v in np.unique(detail_role,return_counts=True)])),
        'reaches': [asdict(v) for v in REACHES],
        'feeders': [asdict(v) for v in FEEDERS],
        'bedrock_packets': PACKETS,
        'source_use': 'Both admitted fixed sections and the F3 image were viewed. All locations, parameters and shapes were set on the analytical fixture. No Swiss ground arrays, numerical calibration or copied geography.',
        'acceptance': 'Target only. Raw terminal and relationship residuals are exposed for the subsequent joint fitting step.',
        'identity': {key: {'path': str(v),**file_identity(v)} for key,v in files.items()},
        'outputs': {f.name:file_identity(f) for f in sorted(a.out.iterdir()) if f.is_file()},
        'runtime': {
            'platform': platform.platform(),
            'executable': sys.executable,
            'python': sys.version,
            'packages': {name: importlib.metadata.version(name) for name in ('numpy','scipy','Pillow')}
        }
    }
    (a.out/'TARGET.json').write_text(json.dumps(report,indent=2,default=lambda v: v.item())+'\n',encoding='utf-8')


if __name__=='__main__':
    dispatch(main)

