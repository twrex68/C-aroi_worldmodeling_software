"""Candidate geometry and lossless native-row readback for the E021 review."""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

import cearoi_metric_v1 as metric
from geometry import BBOX, X0, X1, Y0, Y1, runs
from map_art import masked_edge, near_lake, shore_tree


def polyline_cells(knots):
    cells=[]
    for (a,b),(c,d) in zip(knots,knots[1:]):
        length=max(abs(c-a),abs(d-b))
        if not length:
            continue
        for pt in zip(np.rint(np.linspace(a,c,length+1)).astype(int),
                      np.rint(np.linspace(b,d,length+1)).astype(int)):
            if not cells or pt!=cells[-1]:
                cells.append(tuple(map(int,pt)))
    return cells


def clip_lines(cells, allowed):
    chains=[]
    current=[]
    for y,x in cells:
        if Y0<=y<Y1 and X0<=x<X1 and allowed[y-Y0,x-X0]:
            current.append([y,x])
        elif current:
            chains.append(current)
            current=[]
    if current:
        chains.append(current)
    return [chain for chain in chains if len(chain)>=2]


def encode_mask(mask):
    return [[int(row+Y0),runs(mask[row])] for row in np.flatnonzero(mask.any(axis=1))]


def readback(layers, selected, lines):
    field=layers['district'] & layers['dry']
    if not np.any(selected) or np.any(selected & ~field) or not lines:
        raise ValueError('Candidate needs a nonempty footprint and boundary on registered E021 land')
    reg=layers['reg']
    y=np.arange(Y0,Y1)
    lat,_=reg.latlon(y,X0)
    areas=reg.cell_area_km2(lat)
    # Row-by-row counts are lossless and keep the machine-readable proposal small.
    encoded=encode_mask(selected)
    restored=np.zeros_like(selected)
    for yy,spans in encoded:
        for left,right in spans:
            restored[yy-Y0,left-X0:right-X0]=True
    if not np.array_equal(restored,selected):
        raise ValueError('Native candidate mask did not round-trip')
    if any(not field[yy-Y0,xx-X0] for chain in lines for yy,xx in chain):
        raise ValueError('Boundary leaves the declared district or crosses water')
    near_cells=0
    shore=shore_tree(layers)
    for index in range(0,len(selected),48):
        yy,xx=np.nonzero(selected[index:index+48])
        if len(yy):
            near_cells+=int(near_lake(shore,reg,yy+index+Y0,xx+X0).sum())
    segments=[]
    for chain in lines:
        yy,xx=np.array(chain).T
        lat,lon=reg.latlon(yy,xx)
        length=float(metric.gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:]).sum())
        segments.append(dict(native_cell_centres_yx=chain,length_of_raster_centre_chain_km=length,
                             start_lat_lon=[float(lat[0]),float(lon[0])],
                             end_lat_lon=[float(lat[-1]),float(lon[-1])]))
    return dict(native_coordinates='LP sheet row, column; cell centres. Run intervals exclude their upper bound.',
                selected_native_cells=int(selected.sum()),e021_dry_native_cells=int(field.sum()),
                selected_area_km2=float(areas @ selected.sum(axis=1)),
                e021_dry_area_km2=float(areas @ field.sum(axis=1)),
                selected_lake_country_native_cells=near_cells,
                e021_dry_lp8_native_cells=int((field&layers['lp8']).sum()),
                selected_lp8_native_cells=int((selected&layers['lp8']).sum()),
                selected_mask_y_xruns=encoded,northern_limit_segments=segments,
                lake_country_distance='Cëaroi great-circle distance to the nearest registered shore cell centre. '
                                      '125 statute miles, about 201 km. Native classification has pixel-scale shore uncertainty.')


def nearest_pair(a,b,reg):
    """Closest geodesic cell-centre pair between two disjoint feature footprints in this window."""
    ay,ax=np.nonzero(masked_edge(a))
    by,bx=np.nonzero(masked_edge(b))
    alat,alon=reg.latlon(ay+Y0,ax+X0)
    blat,blon=reg.latlon(by+Y0,bx+X0)
    chord,other=cKDTree(metric.unit_xyz(blat,blon)).query(metric.unit_xyz(alat,alon))
    i=int(chord.argmin())
    j=int(other[i])
    return dict(distance_km=float(metric.gc_km(alat[i],alon[i],blat[j],blon[j])),
                first_yx=[int(ay[i]+Y0),int(ax[i]+X0)], second_yx=[int(by[j]+Y0),int(bx[j]+X0)])


def proposed(layers):
    district=layers['district'] & layers['dry']
    ranges=layers['ranges']
    reg=layers['reg']
    oritha=ranges==3
    oritha_east=X1-1-np.argmax(oritha[:,::-1],axis=1)
    x=np.arange(X0,X1)
    y=np.arange(Y0,Y1)
    eastern_flank=oritha.any(axis=1)[:,None] & (x[None,:]>oritha_east[:,None])
    eligible=district & (ranges==0) & eastern_flank
    # The probe puts the east face inside E021 at 2624 and the district neck at 2784.
    # Join the first off-range cell to the last E021 cell on the narrower neck parallel.
    start_y,end_y=2624,2784
    start_x=int(oritha_east[start_y-Y0]+1)
    end_x=int(x[eligible[end_y-Y0]][-1])
    if not eligible[start_y-Y0,start_x-X0] or not eligible[end_y-Y0,end_x-X0]:
        raise ValueError('Registered candidate endpoints are missing')
    knots=[(start_y,start_x),(end_y,end_x)]
    line=polyline_cells(knots)
    lines=clip_lines(line,eligible)
    if len(lines)!=1 or len(lines[0])!=len(line):
        raise ValueError('The proposed north edge leaves continuous E021 land on the eastern range flank')
    threshold=np.rint(np.interp(x,[start_x,end_x],[start_y,end_y])).astype(int)
    south=eligible & (y[:,None]>=threshold[None,:])
    cohorts,_=ndimage.label(south,structure=np.ones((3,3),int))
    which=cohorts[start_y-Y0,start_x-X0]
    selected=(cohorts==which)
    if not which or any(not selected[yy-Y0,xx-X0] for yy,xx in line):
        raise ValueError('The proposed substrate and limit are disconnected')
    # Consecutive range-foot cells can face east, but the adjacent western limb belongs to a
    # distinct geographic setting. The rowwise cover requires actual flanking ranges on both sides.
    east_ranges=(ranges==4)|(ranges==5)
    east_limit=X0+np.argmax(east_ranges,axis=1)
    southernmost_carrand=int(np.nonzero((layers['lakes']==1).any(axis=1))[0][-1]+Y0)
    inside_core=eastern_flank & east_ranges.any(axis=1)[:,None] & (x[None,:]<east_limit[:,None]) & (y[:,None]>southernmost_carrand)
    verified=readback(layers,selected,lines)
    lp8=layers['dry'] & layers['lp8']
    verified.update(e021_dry_south_of_carrand_between_range_edges=int((district & inside_core).sum()),
                    southernmost_carrand_shore_row=southernmost_carrand,
                    e021_dry_to_lp8_dry_nearest_pair_in_window=nearest_pair(district,lp8,reg),
                    proposed_to_lp8_dry_nearest_pair_in_window=nearest_pair(selected,lp8,reg),
                    proposed_to_carrand_nearest_pair_in_window=nearest_pair(selected,layers['lakes']==1,reg),
                    fixed_range_cells_selected=int(np.count_nonzero(selected & (ranges>0))))
    if verified['fixed_range_cells_selected'] or verified['selected_lp8_native_cells'] or verified['e021_dry_south_of_carrand_between_range_edges']:
        raise ValueError('Candidate interpretation disagrees with the measured source relationships')
    south_row=int(y[selected.any(axis=1)][-1])
    anchors=[]
    for name,row,col,basis in [
        ('Kav Oritha foot',start_y,start_x,'First eligible E021 cell immediately east of the registered R03 footprint at native row 2624.'),
        ('Eastern district edge',end_y,end_x,'Easternmost dry E021 cell at row 2784, where the eastern tongue narrows from three district blocks to two.'),
        ('Southern end of the proposed tongue',south_row,int(x[selected[south_row-Y0]][-1]),
         'Last native row of the connected E021 tongue on the east side of Oritha. District land farther south lies west of its eastern face.')]:
        lat,lon=reg.latlon(row,col)
        anchors.append(dict(name=name,native_yx=[row,col],lat_lon=[float(lat),float(lon)],basis=basis))
    gap=verified['proposed_to_lp8_dry_nearest_pair_in_window']['distance_km']
    doc=dict(
        deck='A possible extension onto the eastern flank of Kav Oritha, west of the Carrand.',
        reason=f'The line joins the foot of Kav Oritha to the eastern district edge. Only the orange tongue to its south is proposed. The Shieldwall side stays open. The tongue ends {gap:,.0f} km from mapped LP-8; the intervening ground remains unclassified by this proposal.',
        detail_bbox=[2370,2460,3090,3675],
        detail_labels=[dict(text='Range foot',anchor_yx=[start_y,start_x],offset=[-68,-38]),
                       dict(text='District edge',anchor_yx=[end_y,end_x],offset=[71,28]),
                       dict(text='Northern extent unresolved',anchor_yx=[2495,3060],offset=[5,-25])],
        anchors=anchors, geometry=verified,
        interpretation='Orange is a proposed additional E021 substrate footprint. The registered southern reference is the country south of the Carrand between Kav Oritha and Kav Alar / Num Ista (3,000–5,000 ft). The E021 tongue is north of that reference. Mapped LP-8 supplies a fixed witness on the eastern collision front. Neither a cross-district continuation nor heights are assigned by this plate.',
        basis='A diagonal interpolation between the registered range foot and district neck is an editorial proposal. Its endpoints and clipped southern extent use source features. No sedimentological break or measured height change locates this line.',
        selection_rule='Connected E021 dry land immediately east of R03 and on or south of the proposed chord, with fixed ranges and registered water excluded. The cutoff continues at the endpoint latitude on columns beyond either endpoint. The district edge ends the proposed footprint.',
        surface_rule='The current 125-mile rule around Saral, Carrand, Wuran, and Osul applies independently to land. Hatching marks that surface treatment even where the substrate is colored.')
    return selected,lines,doc
