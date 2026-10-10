"""Source-stage plain datum scaffold, never an edit of inherited terrain.

The selected lakes provide four independent height targets. This control payload
fits the surrounding plain datum, explicitly leaving feature relief, transitions,
outlet carving and hydrology to the repaired production consumers.
"""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
import survey_carrand_relief_v1 as survey
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_land_scaffold_v2.json'


def worker(report):
    cfg=load_json(PROFILE);inputs=cfg['inputs'];p=lambda k:ROOT/inputs[k]['path']
    for k,v in inputs.items():
        if file_identity(p(k))['sha256']!=v['sha256']:raise ValueError('Input '+k)
    selection=load_json(p('selection'))
    saral=load_json(p('saral_approval'))
    for key in ('plate','control'):
        if file_identity(ROOT/saral[key]['path'])['sha256']!=saral[key]['sha256']:raise ValueError('Saral approved source')
    if not selection['approved'] or selection['selection']!='middle':raise ValueError('Middle family not selected')
    with np.load(p('mask'),allow_pickle=False) as a:mask=a['water_feature_id']
    with np.load(p('crop'),allow_pickle=False) as a:land=a['land_final'];cls=a['cls']
    bbox=cfg['bbox_y0_y1_x0_x1'];y0,y1,x0,x1=bbox;h,w=mask.shape
    z=survey.read_crop(p('terrain'),bbox)
    raised=np.zeros(mask.shape,bool);a=np.load(p('raise_mask'),allow_pickle=False)
    raised[1150-y0:3424-y0,:]=a[:,x0-2088:x1-2088];del a
    # Removed barrier cells must not acquire plain or shoreline controls.
    removed=np.zeros(mask.shape,bool)
    with np.load(p('outlet_patch'),allow_pickle=False) as a:
        removed[1180-y0:2160-y0,3400-x0:4680-x0]=a['remove_artificial_barrier']
    dry=(land>0)&~np.isin(cls,(0,1,2,3))&(mask==0)&~removed
    plain=dry&(cls==12)&raised
    q=cfg['coarse_step_native_cells'];ch=math.ceil(h/q);cw=math.ceil(w/q)
    coarse_codes=np.zeros((ch,cw),np.uint8)
    records=[];indices=[];targets=[];codes=[];shells=[];all_shore_indices=[];all_shore_min=[]
    native_membership=np.zeros(mask.shape,np.uint8)
    shore_membership=np.zeros(mask.shape,np.uint8)
    # Interior coarse lake controls are extended to own actual 12-cell plain ring.
    for code,name in enumerate(('carrand','wuran','osul','saral'),1):
        body=mask==code;envelope=body.copy();shell=np.zeros(mask.shape,np.uint8)
        for depth in range(1,cfg['ring_cells']+1):
            grown=ndi.binary_dilation(envelope,np.ones((3,3),bool));shell[grown&~envelope]=depth;envelope=grown
        ring=(shell>0)&plain;shore=(shell==1)&dry
        if np.any(ring&(native_membership>0)):raise ValueError('Overlapping lake plain rings')
        if np.any(shore&~raised):raise ValueError('Shore outside authored raise')
        native_membership[ring]=code;shore_membership[shore]=code
        L=selection['lakes'][name]['design_surface_m'];goal=selection['lakes'][name]['required_plain_mean_m']
        raw=z[ring].astype(np.float64);d=shell[ring].astype(np.float64)
        p10,p50,p90=np.percentile(raw,[10,50,90]);scale=max(float(p90-p10),1.)
        tex=np.tanh((raw-p50)/scale)
        # 2–3 m minimum bank margin; bounded variation survives on the first shell.
        margin=cfg['minimum_shore_margin_m']+.5*(1+tex)
        shape=(d-1)/(cfg['ring_cells']-1)*(1+cfg['ring_texture_fraction']*tex)
        amplitude=(goal-L-float(margin.mean()))/float(shape.mean())
        if amplitude<=0:raise ValueError('No positive inland rise')
        fitted=(L+margin+amplitude*shape).astype(np.float32)
        if abs(float(fitted.mean(dtype=np.float64))-goal)>cfg['surface_control_precision_m']:raise ValueError('Plain mean fit')
        flat=np.flatnonzero(ring).astype(np.uint32)
        indices.append(flat);targets.append(fitted);codes.append(np.full(len(flat),code,np.uint8));shells.append(d.astype(np.uint8))
        si=np.flatnonzero(shore).astype(np.uint32);all_shore_indices.append(si);all_shore_min.append(np.full(len(si),L+cfg['minimum_shore_margin_m'],np.float32))
        # A broad regional plateau datum continues the last shell's mean rise.
        outer=float(fitted[d==cfg['ring_cells']].mean(dtype=np.float64))
        by,bx=np.nonzero(body);coarse_codes[by//q,bx//q]=code
        ry,rx=np.nonzero(ring);coarse_codes[ry//q,rx//q]=code
        layers=[]
        for layer in range(1,cfg['ring_cells']+1):
            sel=d==layer;v=fitted[sel];base=raw[sel]
            layers.append({'native_shell':layer,'plain_cells':int(sel.sum()),'datum_mean_m':float(v.mean(dtype=np.float64)),
                'datum_min_m':float(v.min()),'datum_max_m':float(v.max()),'F80_mean_m':float(base.mean())})
        records.append({'id':'cearoi.lake.'+name,'code':code,'lake_surface_m':L,'plain_ring_cells':len(flat),
            'target_plain_mean_m':goal,'fitted_plain_datum_mean_m':float(fitted.mean(dtype=np.float64)),
            'minimum_plain_datum_m':float(fitted.min()),'maximum_plain_datum_m':float(fitted.max()),
            'minimum_plain_shore_clearance_m':float((fitted[d==1].astype(float)-L).min()),
            'shore_cells':len(si),'nonplain_shore_cells':int((shore&(cls!=12)).sum()),
            'minimum_shore_constraint_m':L+cfg['minimum_shore_margin_m'],
            'outer_regional_plain_datum_m':outer,'shape_amplitude_m':amplitude,
            'texture_p10_p50_p90_m':[float(p10),float(p50),float(p90)],'texture_scale_m':scale,
            'F80_plain_mean_m':float(raw.mean()),'plain_target_below_F80_cells':int((fitted<raw).sum()),
            'largest_plain_rebase_down_m':float(np.maximum(raw-fitted,0).max()),
            'largest_plain_rebase_up_m':float(np.maximum(fitted-raw,0).max()),'layers':layers,
            'meaning':'Rebuilt plain-base targets; lower values than F80 are not permission to shave mountains or apply a post-process raster patch.'})
        del body,envelope,grown,shell,ring,shore,raw,d,tex,margin,shape,fitted,flat,by,bx,ry,rx
    # Smoothly interpolate four regional base datums on a small lattice; exact
    # native shoreline/ring constraints are supplied separately, not resampled away.
    _,near=ndi.distance_transform_edt(coarse_codes==0,return_indices=True)
    nearest=coarse_codes[tuple(near)];del near
    levels=np.array([0,*[v['outer_regional_plain_datum_m'] for v in records]],np.float64)
    coarse=levels[nearest]
    coarse=ndi.gaussian_filter(coarse,sigma=cfg['coarse_smoothing_sigma_cells'],mode='nearest').astype(np.float32)
    coarse_valid=raised[::q,::q].copy()
    flat=np.concatenate(indices);values=np.concatenate(targets);feature=np.concatenate(codes);depth=np.concatenate(shells)
    sidx=np.concatenate(all_shore_indices);smin=np.concatenate(all_shore_min)
    if len(np.unique(flat))!=len(flat) or len(np.unique(sidx))!=len(sidx):raise ValueError('Nonexclusive controls')
    if not np.all(plain.ravel()[flat]) or np.any(removed.ravel()[flat]):raise ValueError('Wrong plain scope')
    if np.any(values<cfg['land_floor_m']):raise ValueError('Plain floor')
    # Spherical areas of native ring controls; no slow interval per-cell evaluator.
    world,frame=inv.geometry(load_json(p('geometry')));t=frame.transform
    yy=flat//w+y0;xx=flat%w+x0
    lat=np.radians(t[3]+t[4]*xx+t[5]*yy)
    fac=world.planet.radius_m**2*(math.pi/180)**2*abs(t[1]*t[5]-t[2]*t[4])*float(np.sinc(t[4]/360)*np.sinc(t[5]/360))/1e6
    area=fac*np.cos(lat)
    for r in records:r['plain_control_area_km2']=float(area[feature==r['code']].sum())
    payload=report.with_name('CARRAND_MIDDLE_LAND_SCAFFOLD_v2.npz')
    with payload.open('xb') as f:np.savez_compressed(f,coarse_plain_datum_m=coarse,coarse_valid=coarse_valid,
        native_plain_ring_index=flat,native_plain_ring_datum_m=values,native_plain_ring_lake_code=feature,native_plain_ring_shell=depth,
        native_shore_index=sidx,native_shore_minimum_m=smin,native_origin_yx=np.array([y0,x0],np.int32),native_shape=np.array([h,w],np.int32))
    out=report.with_name('CARRAND_MIDDLE_LAND_SCAFFOLD_v2.json')
    record={'schema':'carrand-selected-middle-land-scaffold-v1','inputs':inputs,'scope':cfg['scope'],'consumer_rule':cfg['consumer_rule'],
        'native_application_predicate':'Within the pinned R138 mask AND native land_final==1 AND cls==12 AND water_feature_id==0 AND outside the removed barrier. Coarse validity marks interpolation support only, never a terrain-write mask.',
        'physical_scope':'Plain-base controls only. The 92 nonplain shore cells receive minimum-height constraints, not substituted terrain heights. All rough-country and mountain relief must be regenerated and carried by the source producers.',
        'selected_family':'middle','datum':'planet_mean_sea_level','method':cfg['design_method'],'parameters':{k:cfg[k] for k in ('ring_cells','coarse_step_native_cells','coarse_smoothing_sigma_cells','minimum_shore_margin_m','ring_texture_fraction','surface_control_precision_m')},
        'native_origin_yx':[y0,x0],'native_shape':[h,w],'plain_control_cells':len(flat),'all_dry_shore_constraint_cells':len(sidx),
        'lakes':records,'coarse_plain_datum_range_m':[float(coarse[coarse_valid].min()),float(coarse[coarse_valid].max())],
        'near_shore_metric':'12 native eight-neighbour shells, matching the inherited R12 diagnostic; not a constant-km band or a prescribed physical slope.',
        'native_formula':'H + 2 + 0.5*(1+tanh((F80-p50)/(p90-p10))) + amplitude*((shell-1)/11)*(1+0.25*tanh((F80-p50)/(p90-p10))); amplitude fits the arithmetic plain-ring mean to H+35.',
        'regional_lattice_role':'Smoothed nearest-lake outer plain datum, sampled every 8 native cells. Exact native ring targets take precedence in a consumer. Final source-stage interpolation must enforce those targets and seamless joins; this payload is not a seamless final terrain field.',
        'payload':{'path':payload.relative_to(ROOT).as_posix(),**file_identity(payload)},
        'prior_terrain_arrays_modified':False,'approved_water_footprint_modified':False,'water_cells_with_plain_controls':0,
        'nonplain_terrain_replaced':False,'source_stage_integration_complete':False,'physical_shore_relief_complete':False,'solve_ready':False,
        'unresolved':['Integrate source plain datum and exact mean/shore constraints with feature relief and carry through real stages; do not substitute this coarse scaffold for terrain.',
            'Blend native shoreline constraints into regional lattice, nonplain features and authored raise-boundary transitions; prove seams and relief.',
            'Preserve separate water masks and apply open-channel patch; carve connecting channels, Saral and falls with their separate approved geometry.',
            'Resolve all local receiving-bay datums and beds; these are not assigned from the regional plain lattice.',
            'R138 extends beyond this lake-support crop; the producer must cover the full registered extent and surrounding transition support.']}
    write_new_json(out,record)
    plate=report.with_name('CARRAND_MIDDLE_LAND_SCAFFOLD_v2.png');render(mask,cls,raised,removed,coarse,coarse_valid,values,flat,record,plate)
    for k,v in inputs.items():
        if file_identity(p(k))['sha256']!=v['sha256']:raise ValueError('Source changed '+k)
    write_new_json(report,{'passed':True,'solve_ready':False,'plain_control_cells':len(flat),'shore_constraint_cells':len(sidx),
        'maximum_mean_error_m':max(abs(v['fitted_plain_datum_mean_m']-v['target_plain_mean_m']) for v in records),
        'minimum_plain_shore_clearance_m':min(v['minimum_plain_shore_clearance_m'] for v in records),
        'artifacts':{p.name:file_identity(p) for p in (payload,out,plate)}})


def render(mask,cls,raised,removed,coarse,valid,values,flat,r,path):
    # This map displays plain datum controls, not a fabricated terrain rendering.
    outw,outh=1080,902;h,w=mask.shape;q=r['parameters']['coarse_step_native_cells']
    py=np.minimum((np.arange(outh)*h/outh).astype(int),h-1);px=np.minimum((np.arange(outw)*w/outw).astype(int),w-1)
    sampled=mask[np.ix_(py,px)];region=raised[np.ix_(py,px)];classes=cls[np.ix_(py,px)]
    base=coarse[np.ix_(np.minimum(py//q,coarse.shape[0]-1),np.minimum(px//q,coarse.shape[1]-1))]
    amount=np.clip((base-500)/650,0,1)
    low=np.array([237,222,180]);high=np.array([153,105,88]);colour=(low[None,None,:]*(1-amount[:,:,None])+high[None,None,:]*amount[:,:,None]).astype(np.uint8)
    rgb=np.full((outh,outw,3),(228,228,220),np.uint8);sel=region&(classes==12);rgb[sel]=colour[sel]
    # The inherited class map shows features in neutral context; no substituted summit heights.
    rgb[region&~np.isin(classes,(0,1,2,3,12))]=(159,164,153)
    palette={1:(57,131,188),2:(36,155,127),3:(126,102,183),4:(62,129,145),5:(103,180,184),6:(156,136,108)}
    for code,col in palette.items():
        if code!=6:rgb[sampled==code]=col
    rgb[sampled==6]=colour[sampled==6]
    # Exact lake-side native control band, visually sampled onto this regional plate.
    ry,rx=np.unravel_index(flat,(h,w));u=np.minimum((rx*outw/w).astype(int),outw-1);v=np.minimum((ry*outh/h).astype(int),outh-1)
    val=np.clip((values-500)/650,0,1);rgb[v,u]=(low[None,:]*(1-val[:,None])+high[None,:]*val[:,None]).astype(np.uint8)
    rgb[removed[np.ix_(py,px)]]=(103,180,184)
    im=Image.new('RGB',(1770,1260),'white');im.paste(Image.fromarray(rgb),(35,145));d=ImageDraw.Draw(im)
    f=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
    b=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    ink=(26,47,61);muted=(76,88,95)
    d.text((35,24),'Carrand | selected middle elevations and surrounding plain controls',font=b(29),fill=ink)
    d.text((35,69),'PLAIN-BASE SCAFFOLD  •  Lake elevations selected by the author  •  Terrain build and feature relief still to follow',font=f(20),fill=muted)
    # Draw the already approved Saral vectors, never the historical code-6 locator.
    saral_approval=load_json(ROOT/r['inputs']['saral_approval']['path'])
    saral=load_json(ROOT/saral_approval['control']['path'])
    for feat in saral['features']:
        key=next((k for k in feat if k.startswith('course')),None)
        if key is None:continue
        pts=[(35+(x-2100)*outw/w,145+(y-1120)*outh/h) for y,x in feat[key]]
        d.line(pts,fill=(112,69,36),width=3 if feat['id']=='saral.main' else 1)
    for rec in r['lakes']:
        code=rec['code'];sy,sx=np.nonzero(sampled==code)
        centre=np.array([sy.mean(),sx.mean()]);j=int(np.argmin((sy-centre[0])**2+(sx-centre[1])**2))
        name=rec['id'].rsplit('.',1)[-1];L=int(5*round(rec['lake_surface_m']/5))
        label=name.title()+'  '+f'{L:,} m';width=d.textlength(label,font=b(22))
        x=max(40,min(35+sx[j]-width/2,1110-width));y=145+sy[j]-13
        d.text((x,y),label,font=b(22),fill=(16,45,57),stroke_width=1,stroke_fill=(232,240,238))
    d.text((1145,145),'Selected lake / required plain mean',font=b(21),fill=ink)
    for i,rec in enumerate(r['lakes']):
        y=190+i*183;name=rec['id'].rsplit('.',1)[-1].title();L=rec['lake_surface_m'];mean=rec['fitted_plain_datum_mean_m']
        d.text((1145,y),f'{name}: {5*round(L/5):,.0f} m / {5*round(mean/5):,.0f} m',font=b(21),fill=ink)
        x0,y0,x1,y1=1190,y+55,1702,y+143
        for height in (0,35,70):
            sy=y1-height/90*(y1-y0);d.line((x0,sy,x1,sy),fill=(218,225,228));d.text((1148,sy-8),str(height),font=f(14),fill=muted)
        pts=[(x0+(v['native_shell']-1)/11*(x1-x0),y1-(v['datum_mean_m']-L)/90*(y1-y0)) for v in rec['layers']]
        d.line(pts,fill=(181,110,58),width=4)
        d.text((x0,y1+5),'shore',font=f(14),fill=muted);d.text((x1-135,y1+5),'12 native cells inland',font=f(14),fill=muted)
        d.text((1145,y+28),'Plain datum above local lake (m)',font=f(16),fill=muted)
    y=955
    for text in ('Four independent water surfaces.','Each plain-ring mean is lake +35 m.','Minimum shore control: lake +2 m.','Existing channels stay open in the masks.'):
        d.text((1145,y),text,font=f(19),fill=ink);y+=28
    # Show numeric colour endpoints without implying final terrain shading.
    d.text((35,1015),'Plain datum: light ~550 m  →  dark ~1,115 m',font=f(17),fill=ink)
    d.text((35,1074),'Colour shows proposed plain-base height; grey shows existing feature classes. It does not show completed mountain or canyon relief.',font=f(18),fill=ink)
    for j,line in enumerate(('This rebuild scaffold replaces incompatible inherited plain-base values; it is not a uniform lift of the old elevation raster.',
        'Exact native shore constraints accompany the regional lattice. Their joins, mountain-base carry and the full raise extent still need producer integration.',
        'Lake masks, broad flow order, Saral course and the approved open Carrand Falls / northward estuary geography are preserved.')):
        d.text((35,1115+j*32),line,font=f(17),fill=muted)
    im.save(path)


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(survey.__file__),Path(inv.__file__))))
