"""Carve a fork by drawing the inherited terraced bank inland along sketched arms."""
import numpy as np
from scipy.ndimage import gaussian_filter, grey_closing, map_coordinates
from scipy.spatial import cKDTree

from .terrain_inherited import COURSES, _sample_course


def trunk_rows(center, course, size):
    """Principal-course centerline in north-up crop coordinates, one row per column."""
    cy, cx = center
    half = size // 2
    xy, _ = _sample_course(COURSES["canyon_mesa"][course])
    world_x = (np.arange(size) + cx - half) * 50. - 3200.
    world_y = np.interp(world_x, xy[:, 0], xy[:, 1])
    return cy + half - (world_y + 3200.) / 50.


def smoothstep(t):
    t = np.clip(t, 0., 1.)
    return t*t*(3.-2.*t)


def carve(parent, sketch, center, course):
    if parent.shape != (201, 201) or not np.isfinite(parent).all():
        raise ValueError("Expected a finite 10 km by 10 km native window")
    rows, cols = np.indices(parent.shape)
    points = np.column_stack((cols.ravel(), rows.ravel()))
    trunk = trunk_rows(center, course, parent.shape[1])
    head_x, head_y = sketch[0]["path"][-1]
    side = np.sign(head_y - trunk[head_x])
    inland = side * (rows - trunk)
    footprint = np.zeros_like(parent, dtype=float)
    for axis in sketch:
        path, chain = _sample_course(np.array(axis["path"]) * 50.)
        keep = chain >= 0
        path = path[keep] / 50.
        fraction = chain[keep] / chain[-1]
        dist, nearest = cKDTree(path).query(points)
        t = fraction[nearest].reshape(parent.shape)
        # Short lateral ravines open gaps in the shelves around the major spur.
        width = (6. + .115 * axis["width"]) * (1. - .32*t)
        taper = 1. - smoothstep((t-.52)/.48) if axis["head"] else 1.
        # Recesses open to one flank, then pinch against a spur. Keep the
        # head and fork in place while varying wall setback along the axis.
        tangent = np.gradient(path, axis=0)
        tangent /= np.linalg.norm(tangent, axis=1)[:, None]
        offset = points - path[nearest]
        across = (tangent[nearest, 0]*offset[:, 1] - tangent[nearest, 1]*offset[:, 0]).reshape(parent.shape)
        polarity = np.tanh(across/3.)
        phase = chain[keep][nearest].reshape(parent.shape)/580. + path[0, 0]/13.
        setback = 1. + polarity*(.19 + .13*np.sin(phase))
        shoulder = 1. - smoothstep((dist.reshape(parent.shape)/(width*setback)-.21)/1.28)
        footprint = np.maximum(footprint, shoulder*(.25+.75*taper))
    footprint = gaussian_filter(footprint, 1.9)
    edge = np.minimum.reduce([rows, cols, 200-rows, 200-cols])
    # Use the warping only on this bank, with an unmodified 150 m trunk collar.
    weight = footprint * smoothstep((inland-3.)/10.) * smoothstep(edge/10.)
    # Farther inland the floor samples progressively higher on the donor bank.
    # This transports the existing cliff faces and their relief around the spur.
    donor_inland = 4. + .20*np.maximum(inland-4.,0.)
    source_row = rows - side * weight * np.maximum(inland-donor_inland,0.)
    warped = map_coordinates(parent, [source_row, cols], order=1, mode="nearest")
    # Deep headcuts tend to pack several inherited risers into one native
    # sample. Spread the displaced relief across the bank and keep some of
    # the stationary ribs, including relief finer than the displaced beds.
    lowering = np.maximum(parent - warped, 0.)
    broad = gaussian_filter(lowering, 3.5)
    original_ribs = parent - gaussian_filter(parent, 1.4)
    cut = .52*broad + .26*lowering - .35*original_ribs
    feather = smoothstep(footprint/.22) * smoothstep((inland-3.)/10.) * smoothstep(edge/10.)
    bed = parent - feather * np.maximum(cut, 0.)
    # Support the wall toes with a gently varying apron. A disk closing
    # estimates the shoulders spanning a narrow slot without blurring the
    # adjacent ledge crests. Restrict the lift to the new incision.
    dy, dx = np.ogrid[-6:7, -6:7]
    shoulders = grey_closing(bed, footprint=dx*dx+dy*dy <= 36)
    slot = np.maximum(shoulders-bed, 0.)
    apron = .86*slot + .14*gaussian_filter(slot, 1.3)
    bed = np.minimum(parent, bed + feather*apron)
    # Widen the valley bottom on the worked bank. Retain the thalweg
    # and opposite wall. Read the center elevation at native resolution
    # so the new alluvial bench follows the local bed level.
    ix = np.arange(parent.shape[1])
    center_row = np.clip(np.rint(trunk).astype(int), 1, parent.shape[0]-2)
    base = np.minimum.reduce([parent[center_row+d, ix] for d in (-1, 0, 1)])
    # Feather isolated high steps above the bed, keeping the native
    # cross-slope and longitudinal toe variation instead of levelling a strip.
    transition = smoothstep(inland/.9) * smoothstep((4.8-inland)/3.)
    excess = np.maximum(bed-base-12.*np.maximum(inland,0.)-12., 0.)
    return bed - .42 * transition * smoothstep(edge/10.) * np.minimum(excess, 65.)

def cut_spur_recesses(bed, sketch, reentrants, center, course):
    """Expose finite dipping beds on a spur and cut unequal wall reentrants.

    The broad floor ribbon ties the two arms to their existing mouth. Smaller
    hollows end within the intervening sidewalls and split the exposed ledges.
    """
    rows, cols = np.indices(bed.shape)
    points = np.column_stack((cols.ravel(), rows.ravel()))
    bank = rows - trunk_rows(center, course, bed.shape[1])
    fork_x, fork_y = sketch[0]["path"][-1]
    side = np.sign(bank[fork_y, fork_x])
    guard = smoothstep((side*bank-4.)/5.)
    edge = np.minimum.reduce([rows, cols, rows.max()-rows, cols.max()-cols])
    guard *= smoothstep(edge/9.)

    def ribbon(path, radius, floor_width):
        xy, chain = _sample_course(np.asarray(path)*50.)
        keep = chain >= 0
        dist, near = cKDTree(xy[keep]/50.).query(points)
        t = (chain[keep][near]/chain[-1]).reshape(bed.shape)
        d = dist.reshape(bed.shape)
        weight = 1.-smoothstep((d-floor_width)/(radius*(1.-.28*t)))
        return weight, t

    hollow = np.zeros_like(bed)
    for axis, depth, width in zip(sketch[:3], (78.,63.,49.), (7.8,6.9,5.8)):
        weight, t = ribbon(axis["path"], width, 2.6)
        fade = 1.-smoothstep((t-.62)/.38) if axis["head"] else 1.
        hollow = np.maximum(hollow, depth*weight*fade)
    # Distinct overlapping outcrops taper along strike. Broad shelves of
    # weaker rock occur immediately beneath each resistant cap.
    x, y = cols-fork_x, rows-fork_y
    material = bed - 1.5*x + .85*y
    exposure = np.exp(-((x+2.)/32.)**4 - ((y-12.)/32.)**4)
    scarp = np.zeros_like(bed)
    for elevation, offset, extent, depth in ((575.,-8.,24.,41.),
            (738.,8.,36.,64.), (916.,-13.,28.,55.), (1060.,7.,19.,46.)):
        below = elevation-material
        length = np.exp(-((x+.43*y-offset)/extent)**4)
        scarp += depth*length*smoothstep((below+14.)/28.)*(1.-smoothstep(below/105.))
    notches = np.zeros_like(bed)
    for path, width, depth in reentrants:
        weight, t = ribbon(path, width, 1.4)
        notches = np.maximum(notches, depth*weight*(1.-smoothstep((t-.40)/.60)))
    # Set back an individual wall face at each hollow. Sampling from the
    # downhill side carries that specific ledge end around the intervening
    # nose, while neighbouring outlets retreat different distances.
    gy, gx = np.gradient(gaussian_filter(bed, 2.))
    grade = np.maximum(np.hypot(gx,gy), 1.)
    retreat = 6.8*smoothstep(notches/110.)*smoothstep((grade-7.)/18.)
    donor = map_coordinates(bed, [rows-retreat*gy/grade, cols-retreat*gx/grade],
                            order=1, mode="nearest")
    setback = np.clip(bed-donor, 0., 180.)
    # Average competing cuts where they meet. Suppress rock steps on the
    # floor itself and leave their ends exposed at the tributary mouths.
    floor = gaussian_filter(np.maximum(hollow, notches), 1.)
    walls = exposure*scarp*(1.-smoothstep(floor/60.))
    return bed - guard*(floor+walls+.68*setback)


def retain_wall_spurs(parent, bed, sketch, spurs):
    """Retain inherited rock under asymmetric ridge and shoulder breaklines.

    Every section runs left foot, crest, right foot. Interpolate only between
    successive sections; the last section dies into the underlying wall.
    """
    from scipy.interpolate import LinearNDInterpolator

    rows, cols = np.indices(bed.shape)
    points = np.column_stack((cols.ravel(), rows.ravel()))
    available = np.maximum(parent-bed, 0.)
    retained = np.zeros_like(bed)
    for sections in spurs:
        for upper, lower in zip(sections[:-1],sections[1:]):
            vertices = np.array([*upper,*lower], dtype=float)
            faces = LinearNDInterpolator(vertices[:,:2],vertices[:,2],fill_value=0.)
            contribution = faces(points).reshape(bed.shape)
            retained = np.maximum(retained, contribution)
    # Preserve the existing floor at the mouth and on both fork arms.
    distance = np.full(bed.shape,np.inf)
    for axis in sketch[:3]:
        xy, chain = _sample_course(np.asarray(axis["path"])*50.)
        d, _ = cKDTree(xy[chain>=0]/50.).query(points)
        distance = np.minimum(distance, d.reshape(bed.shape))
    support = smoothstep((distance-3.)/4.)
    fraction = gaussian_filter(retained,.65)*support
    return bed + available*fraction


def rebuild_fork_wall(parent, restored, stations, center, course):
    """Loft native cross sections through the common mouth, divided wall and heads.

    Each row of the sketch places five breaklines in west-to-east order:
    rim, major-arm floor, spur crest, minor-arm floor and eastern rim.
    Heights are absolute metres. The exterior and opposite bank remain fixed.
    """
    rows, cols = np.indices(restored.shape)
    table = np.asarray(stations, float)
    sections = np.column_stack([np.interp(np.arange(len(rows)), table[:,0], column)
                                for column in table[:,1:].T])
    field = restored.copy()
    mix = np.zeros_like(restored)
    for y, section in enumerate(sections):
        xs, heights = section[:5], section[5:]
        if (np.diff(xs)<=0).any():
            raise ValueError("Crossed fork-wall breaklines")
        # Flats are measured in grid cells. The arms have different floor
        # widths, and the spur cap tapers to a nose near the common mouth.
        positions = [xs[0]]
        levels = [heights[0]]
        for k in (1,2,3):
            width = min((2.9,1.7,1.9)[k-1], .22*min(xs[k]-xs[k-1],xs[k+1]-xs[k]))
            if k==2:
                width *= .30+.70*smoothstep((y-132.)/19.)
            positions.extend([xs[k]-width,xs[k]+width])
            levels.extend([heights[k],heights[k]+2.])
        positions.append(xs[4])
        levels.append(heights[4])
        field[y] = np.interp(cols[y], positions, levels)
        mix[y] = smoothstep((cols[y]-xs[0])/5.)*smoothstep((xs[4]-cols[y])/5.)

    # Recess the weaker intervals beneath three finite ledges. Their dipping
    # contacts cross more than one wall, pinching out in different places.
    relief = field.copy()
    for elevation, strike, extent, undercut in ((545.,125.,15.,39.),
            (735.,143.,23.,60.), (941.,160.,17.,49.)):
        contact = elevation + 1.8*(cols-94.)-.66*(rows-140.)
        below = contact-field
        exposure = np.exp(-((rows+.22*(cols-94.)-strike)/extent)**4)
        relief -= undercut*exposure*smoothstep((below+9.)/19.)*(1.-smoothstep(below/105.))
    # Anchor exposed faces to native rock relief sampled on the existing
    # terraced bank. Leave the floors readable and the crest cap continuous.
    ribs = parent-gaussian_filter(parent,2.0)
    gy,gx=np.gradient(field)
    relief += .63*map_coordinates(ribs,[rows,np.clip(cols+12,0,200)],order=1,
                                  mode="nearest")*smoothstep((np.abs(gx)-4.)/16.)
    # Short ravines entering the major arm divide its outer face; unequal
    # tongues of talus project into its foot. Fade both before the floor axis.
    west, major = sections[:,0,None], sections[:,1,None]
    flank = np.clip((cols-west)/(major-west),0.,1.)
    exposed = np.sin(np.pi*flank)
    for station, skew, breadth, depth in ((131.,5.,3.4,45.),(141.,-4.,4.7,71.),
                                          (154.,6.,3.8,58.),(162.,2.,2.7,35.)):
        trace = station + skew*(flank-.5)
        recess = smoothstep(1.-np.abs(rows-trace)/breadth)
        debris = smoothstep(1.-np.abs(rows-trace-2.)/(breadth+1.5))
        relief -= depth*recess*exposed*(1.-smoothstep((flank-.60)/.32))
        relief += .52*depth*debris*exposed*smoothstep((flank-.42)/.30)
    relief = np.minimum(parent,relief)
    mix *= smoothstep((rows-table[0,0])/9.)*smoothstep((table[-1,0]-rows)/14.)
    mix *= smoothstep((rows-trunk_rows(center,course,len(rows))-3.)/7.)
    return restored + mix*(relief-restored)


def expose_minor_arm(parent, previous, stations, center, course):
    """Recompose the short arm across strike, keeping its former bed elevations.

    Open the shoulder on the spur side, extend the arm into higher ground,
    and displace finite ledge segments sideways. Keep the western notch
    and its flanking wall fixed through the full length of the long arm.
    """
    table = np.asarray(stations, float)
    r, x = np.indices(previous.shape)
    y = r[:, 0]
    align = np.array([103,114,122,130,136,143,149,155,162,169,177,185])
    if not np.array_equal(table[:,0],align):
        raise ValueError("Minor arm design requires the corresponding fork stations")
    minor = table.copy()
    minor[:,4] = [103,101,103,106,111,114,116,113,109,105,105,113]
    minor[:,5] = [121,121,130,125,128,128,131,129,125,123,122,125]
    minor[:,3] += [0,0,-1,-2,-3,-3,-4,-3,-3,-2,0,0]
    # A narrow strip of high rock above the short floor is a headwall.
    # Restore it on the outside, then carry the inner shelves around noses.
    major = np.interp(y, table[:,0], table[:,2])[:,None]
    crest = np.interp(y, minor[:,0], minor[:,3])[:,None]
    floor = np.interp(y, minor[:,0], minor[:,4])[:,None]
    rim = np.interp(y, minor[:,0], minor[:,5])[:,None]
    new = rebuild_fork_wall(parent,previous,minor,center,course)
    # Wide, gently sloping floor at the junction. The mouth terminates
    # upslope in a shorter arm with a higher bed than the major recess.
    minor_floor = [175,280,343,397,440,484,541,608,706,869,1090,1170]
    floor_z = np.interp(y, minor[:,0], minor_floor)[:,None]
    opening = smoothstep((y[:,None]-113.)/11.)*smoothstep((182.-y[:,None])/13.)
    # The short floor flares at the bend and narrows only at its head.
    half_width = np.interp(y,[113,128,140,152,163,175],[1.6,3.2,4.4,4.1,3.4,1.6])[:,None]
    offset = x-floor
    d = np.abs(offset)
    flank = np.maximum(0.,d-half_width)
    target = floor_z + 2.6*np.minimum(d,half_width) + flank*np.where(offset<0.,29.,35.)
    toes = np.clip(1.-d/np.where(offset<0.,floor-crest,rim-floor),0.,1.)
    cut = np.maximum(new-target,0.)
    cut_weight = opening*smoothstep(toes/.45)
    new -= .80*cut_weight*cut
    # On newly exposed slopes, carry finite rock contacts across the
    # cut. Each contact tapers out along strike before the next appears.
    rock_height = new - 1.25*(x-floor) + .75*(r-145.)
    wall = smoothstep(flank/3.2)*smoothstep(cut/45.)
    for height, row, span, depth in ((564.,136.,9.,28.),(710.,151.,11.,39.),
                                      (862.,164.,8.,31.)):
        interval = height-rock_height
        length = np.exp(-((r+.34*(x-floor)-row)/span)**4)
        new -= wall*length*depth*smoothstep((interval+8.)/20.)*(1.-smoothstep(interval/82.))
    outside = smoothstep((offset-half_width)/6.)*smoothstep((rim+2.-x)/6.)
    new += .62*opening*outside*np.maximum(parent-new,0.)

    # Preserve a tapering ridge between the arms, with unequal spurs on
    # its eastern face. Oblique, short ravines interrupt those projections.
    t = np.clip((x-crest)/(floor-crest),0.,1.)
    fingers = .5 + .5*np.cos((r-132.-8.*t)/4.9)
    ridge = np.clip(1.-np.abs(x-crest)/(2.8+5.5*fingers),0.,1.)
    nose = smoothstep((r-124.)/22.)*smoothstep((175.-r)/16.)
    new += .31*nose*smoothstep(ridge)*np.maximum(parent-new,0.)
    for sy, drift, width in ((141.,-10.,3.2),(157.,5.,4.7)):
        trace = sy + drift*t
        work = np.sin(np.pi*t)*smoothstep(1.-np.abs(r-trace)/width)
        shifted = map_coordinates(new,[r,x+4.8*work],order=1,mode="nearest")
        new -= work*np.clip(new-shifted,0.,78.)
    # The protected strip includes both shoulders of the original dark notch.
    safe = smoothstep((x-major-6.)/5.)*opening*smoothstep((rim+3.-x)/5.)
    safe *= smoothstep((r-trunk_rows(center,course,len(y))-4.)/7.)
    return previous + safe*(np.minimum(new,parent)-previous)


def taper_spur(previous, stations, center, course):
    """Grade a curved rock nose into the mouth and expose its eastern flank."""
    table = np.asarray(stations)
    row, col = np.indices(previous.shape)
    y = row[:,0]
    def profile(rows, values):
        return np.interp(y, rows, values)[:,None]

    stations_y = [103,111,118,125,131,138,145,152,161,170,180]
    axis = profile(stations_y,[101,100,101,104,107,111,114,114,110,105,105])
    floor = profile(stations_y,[165,234,300,368,410,460,520,595,708,900,1120])
    crest = profile(stations_y,[99,99,98,99,98,96,94,94,95,93,91])
    height = profile(stations_y,[165,234,319,426,530,631,763,909,1060,1165,1215])
    half_floor = profile(stations_y,[2.2,3.8,3.5,3.2,3.5,4.5,4.2,3.7,3.1,2.6,2.])
    # The nose begins at the common bed. Keep a narrow crest downstream
    # and vary the cross-slope on its way onto the wider upland shoulder.
    east_toe = np.maximum(axis-half_floor,crest+1.)
    across = np.clip((col-crest)/(east_toe-crest),0.,1.)
    rock = floor+(height-floor)*(1.-across)
    west_slope = np.clip((crest-col)/11.,0.,1.)
    rock -= (height-floor)*west_slope*.8
    # The floor carries through the confluence. Beyond the eastern toe
    # the existing outer bank rises away from it.
    rock += 2.2*np.clip(col-east_toe,0.,2.*half_floor)
    rock += 28.*np.maximum(col-(axis+half_floor),0.)
    # Separate small side spurs with unequal, oblique reentrants. Ridges
    # grow out of the main crest; at the foot only the exposed beds continue.
    surface = rock.copy()
    wall = np.sin(np.pi*across)
    for sy, drift, breadth, reach, depth in (
            (132.,5.,3.1,.78,43.), (142.,-6.5,4.2,.91,68.),
            (154.,-3.,2.9,.68,56.), (164.,5.5,3.7,.86,49.)):
        trace = sy + drift*across
        gully = smoothstep(1.-np.abs(row-trace)/breadth)
        surface -= depth*wall*gully*smoothstep((reach-across)/.23)
    for level, sy, length, depth in ((524.,131.,7.,27.),
            (649.,141.,9.,43.),(788.,152.,7.5,49.),(908.,160.,9.,38.)):
        below = level+.95*(col-95.)-.80*(row-sy)-surface
        lens = np.exp(-((row-sy+3.8*across)/length)**4)
        surface -= depth*wall*lens*smoothstep((below+8.)/17.)*(1.-smoothstep(below/76.))
    # Cut the preceding pass only where it obstructs this graded surface.
    # Use a soft join where the old and new rock surfaces meet.
    excess = np.maximum(previous-surface,0.)
    correction = excess*smoothstep(excess/18.)
    east = smoothstep((axis+half_floor+8.-col)/5.)
    length = smoothstep((row-103.)/5.)*smoothstep((178.-row)/12.)
    major = profile(table[:,0],table[:,2])
    long_arm = smoothstep((col-major-6.)/4.)
    # Preserve the complete checked western notch from row 122 inland.
    west = (1.-smoothstep((row-115.)/7.))*smoothstep((col-axis+10.)/4.) + smoothstep((row-115.)/7.)*long_arm
    bank = smoothstep((row-trunk_rows(center,course,len(y))-2.)/4.)
    # Keep some inherited facets of the face between the two new cuts.
    bed = previous - .70*correction*west*east*length*bank
    # Sweep a low, flared confluence from the minor-arm toe to the actual
    # trunk. An oblique entrance leaves a bank nose visible in both lights.
    # The centerline is sampled in true along-course distance.
    confluence = np.array([[85,110],[91,113],[96,118],[103,122],
                           [106,129],[110,135],[114,145],[113,153]],float)
    path, chain = _sample_course(confluence*50.)
    keep = chain>=0.
    path, chain = path[keep]/50., chain[keep]
    x0,y0 = confluence[0].astype(int)
    tr = trunk_rows(center,course,len(y))
    ix0 = int(np.rint(tr[x0]))
    outlet = np.min(previous[ix0-1:ix0+2,x0])
    # Minimize height over neighboring course samples, rather than switching
    # abruptly between normals at a turn. Patch joins receive no extra cut.
    grade = np.interp(chain/chain[-1],[0,.18,.42,.66,.82,1.],
                      [outlet,outlet+30.,outlet+108.,outlet+222.,outlet+326.,603.])
    throat = np.full_like(bed,np.inf)
    distance = np.full_like(bed,np.inf)
    for k in range(0,len(path),3):
        dx,dy = col-path[k,0],row-path[k,1]
        along = chain[k]/chain[-1]
        d = np.hypot(dx,dy)
        distance = np.minimum(distance,d)
        width = np.interp(along,[0.,.16,.39,.68,1.],[3.9,3.4,2.4,3.1,3.5])
        # Broad, shallow cross-fall through the mouth; regain the original
        # wall grade outside the toe. All dimensions here use native cells.
        toe = np.maximum(d-width,0.)
        surface_k = grade[k]+2.4*np.minimum(d,width)+22.*toe+.48*toe*toe
        throat = np.minimum(throat,surface_k)
    entrance = smoothstep((row-tr[None,:]-.8)/2.5)
    protect = 1.-smoothstep((row-117.)/5.)*(1.-long_arm)
    throat_cut = np.maximum(bed-throat,0.)
    local = smoothstep((12.-distance)/6.)
    bank_face = smoothstep((distance-2.7)/3.)*local
    beds = throat - 1.35*(col-axis) + .9*(row-122.)
    for height, station, span in ((239.,114.,7.),(358.,125.,10.),(483.,137.,8.)):
        below = height-beds
        exposed = np.exp(-((row+.45*(col-axis)-station)/span)**4)
        throat_cut += 22.*exposed*bank_face*smoothstep((below+5.)/14.)*(1.-smoothstep(below/48.))
    bed -= .78*local*entrance*protect*throat_cut*smoothstep(throat_cut/16.)
    # Keep the preceding face's short rock benches on the new long taper.
    # Advect that relief up the face where the new cut displaced a ledge.
    # Remove the equivalent band on the new field to avoid doubling ridges.
    face = smoothstep((col-crest+3.)/5.)*smoothstep((axis-half_floor-col+2.)/5.)
    face *= west*east*length*bank*smoothstep((row-124.)/9.)
    retreat = np.clip((previous-bed)/38.,0.,4.)
    ribs = previous-gaussian_filter(previous,4.8)
    displaced = map_coordinates(ribs,[row+1.6*across,col+retreat],order=1,mode="nearest")
    local_relief = bed-gaussian_filter(bed,4.8)
    bed += face*np.clip(1.22*displaced-local_relief,-78.,78.)
    return bed


def open_tributary_mouth(parent, previous, stations, center, course):
    """Build a single open junction, bounded by two offset rock shoulders."""
    row, col = np.indices(previous.shape)
    trunk = trunk_rows(center,course,len(row))
    # The first point is on the principal bed. The two bends upstream make
    # the short arm cross the bank face, rather than running down its strike.
    outlet_x = 119
    outlet_y = trunk[outlet_x]
    controls = [[outlet_x,outlet_y],[117,100],[112,107],[106,113],
                [102,120],[105,128],[111,137],[114,147]]
    xy, chain = _sample_course(np.asarray(controls)*50.)
    keep = chain >= 0
    xy, chain = xy[keep]/50., chain[keep]
    # Continuous station coordinates through the bend keep the floor free
    # of seams where the nearest-axis sample would jump between segments.
    axis_x = np.interp(row[:,0],xy[:,1],xy[:,0])[:,None]
    lateral = (col-axis_x)/np.sqrt(1.+np.gradient(axis_x[:,0])[:,None]**2)
    t = np.interp(row[:,0],xy[:,1],chain/chain[-1])[:,None]
    outside = np.maximum(xy[0,1]-row,0.)+np.maximum(row-xy[-1,1],0.)
    dist = np.hypot(lateral,outside)
    inset = row-trunk
    main_floor = np.minimum.reduce([previous[np.rint(trunk).astype(int)+d,
                                     np.arange(len(trunk))] for d in (-1,0,1)])
    rise = np.interp(t,[0,.18,.35,.54,.76,1.],[0,14,40,115,259,414])
    base = main_floor[None,:] + rise
    # Compound bank section, with a sloping gravel toe leading to a short
    # rock face. The cut opens wider at the confluence and narrows upstream.
    width = np.interp(t,[0,.16,.42,.67,1.],[5.8,4.8,4.6,4.8,3.7])
    width = width + .9*np.tanh(lateral/3.)*np.sin(1.5*np.pi*t)
    slope = 23.+8.*np.tanh(lateral/3.)
    # Preserve rock noses beside the new opening, with staggered toes and
    # different bedding heights on the facing walls.
    shoulder = smoothstep((dist-width-1.)/6.)*smoothstep((18.-dist)/5.)
    headland = np.exp(-((t-.33)/.25)**4)*np.where(lateral<0.,.54,.32)
    # Rebuild the rim on either side of the opening. Without these two
    # abutments a shallow graded chute merges into the pre-existing cutbank.
    # Extend each nose to the main floor only on its own side of the mouth.
    west_nose = np.exp(-((t-.26)/.21)**4)*smoothstep(-lateral/3.)
    east_nose = np.exp(-((t-.16)/.14)**4)*smoothstep(lateral/3.)
    retained = np.maximum(headland,.87*west_nose+.93*east_nose)
    stock = previous + retained*shoulder*np.maximum(parent-previous,0.)
    # Short shelves run around the asymmetric abutments. Vary the wall
    # setback along the channel to interrupt continuous parallel margins.
    treads = 1.7*np.sin(11.*t+1.) + .9*np.sin(24.*t-.7)
    toe = np.maximum(dist-width-treads*np.tanh(lateral/3.),0.)
    graded = base + .8*np.minimum(dist,width) + slope*toe + 1.05*toe**2
    rock = graded-base
    for level,span,offset in ((58.,.18,.06),(142.,.27,.36)):
        below = level+1.15*lateral-rock
        graded -= 24.*shoulder*np.exp(-((t-offset)/span)**4)*smoothstep((below+8.)/14.)*(1.-smoothstep(below/65.))
    # Retain small, spatially varying facets on the junction walls. Keep
    # the floor low and avoid stamping a repeated terrace across the mouth.
    ribs = parent-gaussian_filter(parent,2.2)
    rough = map_coordinates(ribs,[row+1.8*np.tanh(lateral/5.),col-4.],order=1,mode="nearest")
    graded += np.clip(rough,-35.,35.)*smoothstep(toe/3.)*.64
    shaped = np.minimum(parent, graded)
    transition = smoothstep((dist-width-3.)/7.)
    shaped += transition*(stock-shaped)
    major = np.interp(np.arange(len(row)),np.asarray(stations)[:,0],np.asarray(stations)[:,2])[:,None]
    protect = 1.-smoothstep((row-116.)/6.)*(1.-smoothstep((col-major-6.)/4.))
    active = smoothstep(inset/1.5)*smoothstep((19.-dist)/6.)*smoothstep((1.-t)/.17)*protect
    bed = previous + active*(shaped-previous)
    # Retain the downstream-side rock nose to the end of the tributary.
    # Its east face marks the exit when the opposing wall is sunlit.
    nose_width = 3.5+1.8*np.sin(9.*t+.5)
    nose = np.exp(-((lateral+width+2.6)/nose_width)**2)
    nose *= protect*active*smoothstep(inset/4.)*smoothstep((.63-t)/.22)
    bed += nose*np.minimum(155.,np.maximum(parent-bed,0.))
    # Continue the common floor along the near side of the receiving reach.
    # A local widening at the outlet lets the tributary turn downstream
    # visibly before the bank narrows again.
    downstream = outlet_x-col
    run = smoothstep((downstream+9.)/9.)*smoothstep((35.-downstream)/14.)
    shelf = 1.8+4.8*np.exp(-((downstream-5.)/11.)**2)
    slope_dist = np.maximum(inset-shelf,0.)
    apron = main_floor[None,:]+2.*np.maximum(inset,0.)+16.*slope_dist+1.4*slope_dist**2
    reach = run*smoothstep(inset/1.4)*smoothstep((shelf+6.-inset)/5.)*protect
    return bed-reach*np.maximum(bed-apron,0.)


def carve_offset_noses(parent, outer_bank, center, course, protected):
    """Cut an inset feeder and oblique side hollows into inherited bedrock.

    Between successive side hollows the uncut wedges of bank project into
    the feeder. Stations are in 50 m cells, elevations in metres.
    """
    from scipy.interpolate import PchipInterpolator
    from scipy.ndimage import distance_transform_edt

    y, x = np.indices(parent.shape)
    trunk = trunk_rows(center, course, parent.shape[1])
    outlet = 117
    stations = [trunk[outlet], 102, 110, 118, 126, 134, 143, 151, 160]
    axis = PchipInterpolator(stations, [outlet,115,107,106,110,107,112,115,111])
    station = np.clip(y, stations[0], stations[-1])
    offset = (x-axis(station)) / np.hypot(1.,axis.derivative()(station))
    distance = np.abs(offset)
    outlet_z = parent[round(trunk[outlet]),outlet]
    thalweg = outlet_z + PchipInterpolator(stations,[0,13,34,64,111,174,265,393,535])(station)
    # As the bed swings past a nose, its opposing bank has more toe material.
    half_width = 1.25 + .95*smoothstep(.5+np.sign(offset)*axis.derivative()(station))
    wall = np.maximum(0.,distance-half_width)
    wall_height = 26.*wall + 1.8*wall**2
    # Resistant beds alternate with shorter talus slopes. Their exposure is
    # interrupted where individual side hollows reach the main cut.
    def bedded(height):
        phase = 2.*np.pi*(height + .9*x + .65*y)/108.
        return height + 11.*np.sin(phase)*smoothstep(height/60.)
    surface = thalweg + 1.8*np.minimum(distance,half_width) + bedded(wall_height)
    for join, side, sweep, reach, side_grade in (
            (103.,1.,-.48,13.,20.), (111.,-1.,.85,14.,17.),
            (119.,1.,.62,21.,18.), (131.,-1.,.59,13.,22.),
            (138.,1.,1.12,16.,20.), (149.,-1.,.86,10.,23.)):
        # A tributary ravine rises away from its own confluence. At its
        # head the cut pinches out into original rock.
        along = side*offset
        away = np.abs(y - join - sweep*along)
        at_join = outlet_z + np.interp(join,stations,[0,13,34,64,111,174,265,393,535])
        ravine = at_join + side_grade*along + bedded(32.*away+1.65*away**2)
        weight = smoothstep(along/3.)*smoothstep((reach-along)/5.)
        surface -= weight*np.maximum(surface-ravine,0.)
    cut = np.minimum(parent, surface)
    active = (y>trunk)&~protected
    blend = smoothstep(distance_transform_edt(active)/4.)
    blend *= smoothstep((25.-distance)/10.)*smoothstep((160.-y)/12.)
    return outer_bank + blend*(cut-outer_bank)



def carve_narrowing_hollow(bank, center, protected):
    """Excavate one continuous inset hollow on the existing minor-arm floor."""
    from scipy.interpolate import PchipInterpolator
    from scipy.ndimage import distance_transform_edt

    row, col = np.indices(bank.shape)
    trunk = trunk_rows(center, 0, bank.shape[1])
    outlet_col = 118
    stations = [trunk[outlet_col], 106, 117, 129, 142, 155]
    axis = PchipInterpolator(stations, [outlet_col, 114, 109, 109, 114, 114])
    station = np.clip(row, stations[0], stations[-1])
    lateral = (col-axis(station)) / np.hypot(1., axis.derivative()(station))
    outlet = bank[round(trunk[outlet_col]), outlet_col]
    floor = outlet + PchipInterpolator(stations, [0, 7, 31, 105, 243, 490])(station)
    # One gently asymmetric section tapers downstream. Retain the original
    # slopes and ledge detail wherever they already lie below the cut face.
    half_width = np.interp(station, stations, [1.4, 1.7, 2.1, 2.7, 3.0, 3.0])
    side = np.maximum(np.abs(lateral)-half_width, 0.)
    rise = 1.8*np.minimum(np.abs(lateral),half_width)
    rise += (13.+5.*np.tanh(lateral/3.))*side + 1.15*side**2
    relief = bank-gaussian_filter(bank,1.35)
    cut = np.maximum(0.,bank-floor-rise-.55*relief*smoothstep(side/3.))
    influence = smoothstep((155.-row)/11.)*smoothstep((19.-np.abs(lateral))/5.)
    influence *= smoothstep(distance_transform_edt((row>trunk)&~protected)/3.)
    return bank-influence*cut



def narrow_lower_reach(hollow, rock, center, protected, *, turn_bank=False):
    """Compress the inherited walls toward the existing bed, preserving its grade."""
    from scipy.interpolate import PchipInterpolator
    from scipy.ndimage import distance_transform_edt

    row, col = np.indices(hollow.shape)
    trunk = trunk_rows(center, 0, hollow.shape[1])
    stations = [trunk[118], 106, 117, 129, 142, 155]
    axis = PchipInterpolator(stations, [118, 114, 109, 109, 114, 114])
    station = np.clip(row, stations[0], stations[-1])
    offset = col-axis(station)
    distance = np.abs(offset)
    toe = np.maximum(distance-1., 0.)
    # Draw the bank inward over the whole bend. Leave the axial cells exposed.
    setback = np.interp(station, stations, [0., .58, .88, .75, .55, 0.])
    shift = np.sign(offset)*setback*toe*smoothstep((15.-distance)/10.)
    wall = map_coordinates(hollow, [row, col+shift], order=1, mode="nearest")
    # Retain one continuous rock shoulder on the western flank. Its toe
    # turns onto the receiving bank and dies away at the main valley floor.
    run = row-trunk
    height = np.interp(station, stations, [0., 65., 128., 155., 104., 0.])
    west = smoothstep((-offset-1.)/5.)*smoothstep((15.+offset)/7.)
    shoulder = height*west*smoothstep(run/7.)
    if turn_bank:
        # Let the west shoulder follow the receiving valley downstream.
        # Keep the toe low and use the natural bank face as its upper limit.
        downstream = smoothstep((118.-col)/9.)*smoothstep((col-92.)/10.)
        bend = smoothstep((121.-row)/13.)
        toe_height = 13.*np.maximum(run-1.,0.)*downstream
        wrap = toe_height*smoothstep((-offset-1.)/7.)
        shoulder = (1.-bend)*shoulder + bend*wrap
        wall = hollow + (wall-hollow)*(1.-bend*smoothstep(-offset/3.))
    target = np.maximum(hollow,wall) + shoulder
    exposed = target-hollow
    # Vary slope as the cut crosses successive resistant beds.
    contact = 2.*np.pi*(target+.8*col-.45*row)/108.
    target += 12.*np.sin(contact)*smoothstep(exposed/40.)
    allowed = (run>0)&~protected
    blend = smoothstep(distance_transform_edt(allowed)/4.)*smoothstep((155.-row)/9.)
    return hollow + blend*np.maximum(0.,np.minimum(target,rock)-hollow)

