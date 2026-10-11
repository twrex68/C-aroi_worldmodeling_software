"""Local bed transition candidate between fixed Falls and approved estuary.

The accepted payloads stay immutable. Fill only the small unsupplied wet join,
then grade within a bounded water-path distance of the fixed Falls edge.
"""
from pathlib import Path
from collections import deque
import heapq
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from carrand_falls_terrain_reader_v1 import FallsTerrain

PROFILE=PKG/'profiles/carrand_estuary_transition_v4.json'


def worker(report):
    p=load_json(PROFILE)
    for row in p['inputs'].values():
        assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    approval=load_json(ROOT/p['inputs']['approval']['path']);assert approval['approved']
    review=load_json(ROOT/approval['review']['path'])
    assert file_identity(ROOT/review['payload']['path'])['sha256']==review['payload']['sha256']
    with np.load(ROOT/review['payload']['path'],allow_pickle=False) as f:a={k:f[k] for k in f.files}
    fixed=FallsTerrain(ROOT/review['inputs']['falls_terrain']['path'])
    ee,nn=np.meshgrid(a['east_km'],a['north_km']);old=fixed.sample(ee,nn)
    wet=a['wet'];held=old['kind']==1;proposal=a['proposed'];all_missing=wet&~held&~proposal
    labels,number=ndimage.label(all_missing)
    missing=np.zeros_like(wet);gap_components=[]
    for label in range(1,number+1):
        mask=labels==label;edge=ndimage.binary_dilation(mask)&~mask
        adjacent=bool(np.any(edge&proposal));h=edge&held
        levels=old['water_m'][h]
        terminal=bool(not levels.size or np.max(np.abs(levels))<p['parameters']['terminal_reference_band_m'])
        use=adjacent and terminal
        missing|=mask&use
        gap_components.append(dict(label=label,cells=int(mask.sum()),adjoins_estuary=adjacent,adjoining_fixed_surface_range_m=[float(levels.min()),float(levels.max())] if levels.size else None,selected=use,bounds_en_km=[float(ee[mask].min()),float(ee[mask].max()),float(nn[mask].min()),float(nn[mask].max())]))
    unsupported=all_missing&~missing
    active=wet&~unsupported
    base=np.full(wet.shape,np.nan);base[held]=old['solid_m'][held];base[proposal]=-a['depth_m'][proposal]
    joined=base.copy();height,width=wet.shape
    # Four-neighbour propagation cannot borrow a value across intervening land.
    pending=missing.copy();kernel=np.array([[0,1,0],[1,0,1],[0,1,0]],float)
    passes=0
    while pending.any():
        valid=np.isfinite(joined);count=ndimage.convolve(valid.astype(float),kernel,mode='constant',cval=0)
        total=ndimage.convolve(np.nan_to_num(joined),kernel,mode='constant',cval=0)
        use=pending&(count>0)
        if not use.any():raise ValueError('Unsupplied water component lacks a supported bed boundary')
        joined[use]=total[use]/count[use];pending[use]=False;passes+=1
    # Solve the small gap with its surrounding beds held. This interpolates a
    # join, not an erosion or water-flow model.
    count=ndimage.convolve(active.astype(float),kernel,mode='constant',cval=0)
    iterations=0;residual=0.
    for iterations in range(1,2001):
        total=ndimage.convolve(np.nan_to_num(joined),kernel,mode='constant',cval=0)
        new=total[missing]/count[missing]
        residual=float(np.max(np.abs(new-joined[missing]))) if missing.any() else 0.
        joined[missing]=new
        if residual<1e-8:break
    if residual>=1e-8:raise ValueError('Gap interpolation did not converge')
    filled=joined.copy()
    # Shortest cardinal path on wet cells, with a deterministic seed tie break.
    # It cannot transfer a bed target across a dry peninsula or island.
    distance=np.full(wet.shape,np.inf);donor=np.full(wet.shape,-1,np.int32);queue=[]
    boundary=held&ndimage.binary_dilation(active&~held,structure=kernel>0)
    for y,x in zip(*np.nonzero(boundary)):
        ident=int(y*width+x);distance[y,x]=0;donor[y,x]=ident
        heapq.heappush(queue,(0.,ident,int(y),int(x)))
    radius=float(p['parameters']['join_width_km'])
    while queue:
        dist,origin,y,x=heapq.heappop(queue)
        if dist!=distance[y,x] or origin!=donor[y,x]:continue
        if dist>=radius:continue
        for dy,dx in ((-1,0),(0,-1),(0,1),(1,0)):
            ny,nx=y+dy,x+dx
            if not (0<=ny<height and 0<=nx<width) or not active[ny,nx] or held[ny,nx]:continue
            value=dist+1.
            if value<distance[ny,nx] or (value==distance[ny,nx] and origin<donor[ny,nx]):
                distance[ny,nx]=value;donor[ny,nx]=origin;heapq.heappush(queue,(value,origin,ny,nx))
    band=active&~held&(distance<radius)
    q=np.clip(distance[band]/radius,0,1);weight=1-q*q*(3-2*q)
    joining_bed=base.ravel()[donor[band]]
    joined[band]=filled[band]+weight*(joining_bed-filled[band])
    changed=proposal&(joined!=base)
    new=missing|changed
    delta=np.zeros(wet.shape);delta[changed]=joined[changed]-base[changed]
    # Tests quantify geography only. Positive water-surface design values at
    # the existing edge remain exact and are not silently reset to sea zero.
    checks=dict(accepted_falls_beds_exact=np.array_equal(joined[held],old['solid_m'][held]),
        all_proposed_cells_outside_band_exact=np.array_equal(joined[proposal&~band],base[proposal&~band]),
        all_existing_and_estuary_cells_have_bed=np.isfinite(joined[active]).all(),upstream_unsupplied_fragments_not_assigned=np.isnan(joined[unsupported]).all(),no_beds_on_dry=np.isnan(joined[~wet]).all(),
        all_new_beds_below_mean_sea=np.all(joined[active&~held]<0),islands_excluded=not np.any(new&(old['kind']==2)),
        changes_within_five_km_water_path=not np.any(changed&(distance>=radius)),gap_solve_converged=residual<1e-8)
    checks={k:bool(v) for k,v in checks.items()}
    save=report.parent/'CARRAND_ESTUARY_TRANSITION_v4.npz'
    with save.open('xb') as f:np.savez_compressed(f,east_km=a['east_km'],north_km=a['north_km'],wet=wet,held=held,proposed=proposal,missing_before=missing,unsupported_water=unsupported,transition_band=band,bed_m=joined,base_bed_m=base,filled_bed_m=filled,bed_change_m=delta,donor_flat=donor,wet_path_distance_km=distance,accepted_water_m=old['water_m'])
    rng=lambda values:[float(np.min(values)),float(np.median(values)),float(np.max(values))] if values.size else None
    # Compare adjacent fixed/new bed changes before and after transition.
    diag=load_json(ROOT/p['inputs']['diagnostic']['path'])
    with np.load(ROOT/diag['payload']['path'],allow_pickle=False) as f:edges=f['edge_indices']
    oy,ox,py,px=edges.T;before=base[py,px]-base[oy,ox];after=joined[py,px]-joined[oy,ox]
    metrics=dict(gap_components=gap_components,unsupported_upstream_or_other_samples=int(unsupported.sum()),missing_cells_filled=int(missing.sum()),gap_fill_passes=passes,gap_relaxation_iterations=iterations,gap_residual_m=residual,
        approved_estuary_cells_changed=int(changed.sum()),approved_estuary_cells_unchanged=int((proposal&~changed).sum()),
        fixed_falls_cells=int(held.sum()),change_on_approved_estuary_range_m=rng(delta[changed]),
        new_gap_bed_range_m=rng(joined[missing]),largest_before_adjacent_join_m=float(np.max(np.abs(before))),largest_after_adjacent_join_m=float(np.max(np.abs(after))),
        new_support_bounds_en_km=[float(ee[new].min()),float(ee[new].max()),float(nn[new].min()),float(nn[new].max())])
    plate=report.parent/'CARRAND_ESTUARY_TRANSITION_REVIEW_v4.png'
    render(plate,a,old,joined,missing,changed,metrics)
    control=dict(schema='carrand-estuary-transition-v1',passed=all(checks.values()),inputs=p['inputs'],parameters=p['parameters'],checks=checks,measurements=metrics,
        payload=dict(path=save.relative_to(ROOT).as_posix(),**file_identity(save)),plate=dict(path=plate.relative_to(ROOT).as_posix(),**file_identity(plate)),
        approved=False,question='Accept the short graded bed connection from the Falls into the approved estuary channel, retaining the established Falls beds and the channel beyond the join?',
        scope='Local terminal-estuary joining-bed proposal on a 1 km design grid; unsupplied upstream fragments remain unsupported. Fixed Falls/islands and the main estuary beyond the 5 km water-path band are unchanged. This is not a final fine-grid bank or a hydraulic/tidal solution.')
    write_new_json(report.parent/'CARRAND_ESTUARY_TRANSITION_v4.json',control)
    write_new_json(report,control)


def render(path,a,old,bed,gap,changed,m):
    im=Image.new('RGB',(1800,1320),'#f7f5ed');d=ImageDraw.Draw(im)
    font=lambda s:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',s)
    bold=lambda s:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',s)
    ink='#173b46';muted='#546c70'
    d.text((45,30),'CARRAND | Falls-to-estuary bed connection',font=bold(39),fill=ink)
    d.text((45,88),'LOCAL JOIN FOR REVIEW  |  The estuary channel design is already approved',font=font(25),fill=muted)
    d.text((45,131),'Fixed Falls beds and island land retained. New work is limited to the short joining area.',font=font(24),fill=muted)
    e,n=np.meshgrid(a['east_km'],a['north_km']);xmin,xmax,ymin,ymax=-5,80,-50,130
    iy=(a['north_km']>=ymin)&(a['north_km']<=ymax);ix=(a['east_km']>=xmin)&(a['east_km']<=xmax)
    clip=lambda z:z[np.ix_(iy,ix)]
    mx,my,mw,mh=90,230,425,900
    wet=clip(a['wet']);z=clip(bed);shade_depth=clip(np.where(old['kind']==1,old['depth_m'],-bed));deep=np.clip(np.nan_to_num(shade_depth)/70,0,1)
    rgb=np.asarray([183,222,219])[None,None,:]*(1-deep[...,None])+np.asarray([31,86,127])[None,None,:]*deep[...,None]
    rgb[~wet]=[211,205,181]
    im.paste(Image.fromarray(np.uint8(rgb[::-1])).resize((mw,mh),Image.Resampling.NEAREST),(mx,my));d=ImageDraw.Draw(im)
    xy=lambda x,y:(mx+(x-xmin)/(xmax-xmin)*mw,my+(ymax-y)/(ymax-ymin)*mh)
    for y in range(-40,131,20):
        pt=xy(xmin,y);d.line([pt,xy(xmax,y)],fill='#a0b9b7');d.text((mx-50,pt[1]-10),str(y),font=font(20),fill=muted)
    for x in range(0,81,20):
        pt=xy(x,ymin);d.line([pt,xy(x,ymax)],fill='#a0b9b7');d.text((pt[0]-12,my+mh+12),str(x),font=font(20),fill=muted)
    for mask,color in [(gap,'#e8b34f'),(changed,'#e67b52')]:
        for yy,xx in zip(*np.nonzero(mask&((e>=xmin)&(e<=xmax)&(n>=ymin)&(n<=ymax)))):
            x,y=xy(e[yy,xx],n[yy,xx]);d.rectangle((x-4,y-4,x+4,y+4),outline=color,width=2)
    curve=a['guide_en_km'];sel=(curve[:,0]>=xmin)&(curve[:,0]<=xmax)&(curve[:,1]>=ymin)&(curve[:,1]<=ymax)
    d.line([xy(*v) for v in curve[sel]],fill='white',width=4)
    d.rectangle((mx,my,mx+mw,my+mh),outline=ink,width=2)
    d.text((mx,my-38),'North up | 20 km grid',font=bold(23),fill=ink)
    d.text((mx,my+mh+50),'East / north km from the Falls-course head',font=font(22),fill=muted)
    x,y=xy(20,72);d.line((x,y+45,x,y),fill=ink,width=3);d.polygon([(x,y),(x-6,y+14),(x+6,y+14)],fill=ink);d.text((x+13,y),'N',font=bold(21),fill=ink)
    rx=610
    d.text((rx,218),'What changes here',font=bold(31),fill=ink)
    lines=[('Gold', '#e8b34f',f"{m['missing_cells_filled']} estuary samples gain the missing joining bed."),
           ('Orange','#e67b52',f"{m['approved_estuary_cells_changed']} estuary samples receive a short graded join."),
           ('White','#8cb8bc','Previously approved estuary channel guide.')]
    for i,(label,color,text) in enumerate(lines):
        y=278+i*67;d.rectangle((rx,y+5,rx+17,y+22),fill=color);d.text((rx+30,y),text,font=font(23),fill=ink)
    d.text((rx,505),'Fixed edge to estuary: largest adjacent bed step',font=bold(27),fill=ink)
    d.text((rx,550),f"Before {m['largest_before_adjacent_join_m']:.1f} m  →  after {m['largest_after_adjacent_join_m']:.1f} m",font=bold(33),fill='#147e84')
    d.text((rx,598),'Measured across 1 km map samples; fine continuity remains to fit.',font=font(21),fill=muted)
    d.text((rx,675),'Limits of this proposal',font=bold(28),fill=ink)
    lines=['Blend ends within a 5 km path through existing water.',
           f"{m['approved_estuary_cells_unchanged']:,} estuary samples remain unchanged.",
           'Every sampled accepted Falls bed remains exact.',
           'Coastline and island masks remain unchanged.',
           f"Five upstream edge samples remain outside this estuary work."]
    for i,text in enumerate(lines):d.text((rx,725+i*43),text,font=font(23),fill=ink)
    d.text((rx,1005),'Review: accept this short graded bed connection?',font=bold(27),fill='#147e84')
    d.text((rx,1050),'Fine banks, upstream edge fragments, full terrain stages,',font=font(22),fill=muted)
    d.text((rx,1084),'tidal tailwater and hydrology remain unfinished.',font=font(22),fill=muted)
    d.text((45,1270),'Depth shading: pale = shallow, dark = deeper. Existing land is context. Numerical arrays and prior generations are preserved.',font=font(22),fill=muted)
    im.save(path)


if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(__file__).with_name('carrand_falls_terrain_reader_v1.py'),)))
