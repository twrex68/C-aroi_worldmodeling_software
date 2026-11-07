"""Extend the same producer with qualified-source cross-section extraction.
REUSE CHECK: F87 source sampler/metadata and accepted valley-course payload;
scipy bilinear sampling is already used in the producer. No shaping engine.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v87.py').read_text(encoding='utf-8')
new='''

def extract_earth_valley_sections(height_m, eligible, path_yx, distance_m, step_m,
                                 *, half_width_m=1000., tangent_span_m=500., count=3):
    """Measured lateral guidance, never a prescribed terrain cross-section.

    ALL terrain families/subclasses start and finish with 6-12 varied qualified
    fine GIS examples and scientific imagery. Keep these raw sections varied;
    never replace source valleys with one averaged V, width or universal slope.
    Every sample's full bilinear stencil must stay within approved support.
    """
    from scipy.ndimage import map_coordinates
    z=np.asarray(height_m,float);mask=np.asarray(eligible);path=np.asarray(path_yx,float);d=np.asarray(distance_m,float)
    if z.ndim!=2 or mask.shape!=z.shape or mask.dtype.kind!='b' or path.shape!=(len(d),2):raise ValueError('Source section registration')
    if len(d)<3 or np.any(np.diff(d)<=0) or min(step_m,half_width_m,tangent_span_m)<=0 or count<1:raise ValueError('Source section scale/path')
    if not np.isfinite(z[mask]).all() or not np.isfinite(path).all():raise ValueError('Source section finite support')
    half=int(round(half_width_m/step_m));offsets=np.arange(-half,half+1)*step_m
    lo=np.maximum(d[0],d-tangent_span_m*.5);hi=np.minimum(d[-1],d+tangent_span_m*.5)
    tangent=np.column_stack([np.interp(hi,d,path[:,k])-np.interp(lo,d,path[:,k]) for k in (0,1)])
    length=np.linalg.norm(tangent,axis=1);normal=np.column_stack((-tangent[:,1],tangent[:,0]))/np.maximum(length[:,None],1e-30)
    points=path[:,None,:]+normal[:,None,:]*(offsets[None,:,None]/step_m)
    iy=np.floor(points[:,:,0]).astype(int);ix=np.floor(points[:,:,1]).astype(int)
    inside=(iy>=0)&(ix>=0)&(iy+1<z.shape[0])&(ix+1<z.shape[1]);cy=np.clip(iy,0,z.shape[0]-2);cx=np.clip(ix,0,z.shape[1]-2)
    for dy,dx in ((0,0),(0,1),(1,0),(1,1)):inside &= mask[cy+dy,cx+dx]
    candidates=np.flatnonzero(inside.all(axis=1)&(length>0));chosen=[]
    if len(candidates)<count:raise ValueError('Insufficient complete eligible source sections')
    for target in np.linspace(d[0],d[-1],count+2)[1:-1]:
        pool=candidates[~np.isin(candidates,chosen)]
        if chosen:pool=pool[np.min(abs(d[pool,None]-d[np.asarray(chosen)][None,:]),axis=1)>=half_width_m]
        if not len(pool):raise ValueError('Cannot provide separated reference sections within approved footprint')
        chosen.append(int(pool[np.argmin(abs(d[pool]-target))]))
    chosen=np.asarray(sorted(chosen));coords=points[chosen]
    values=map_coordinates(z,[coords[:,:,0],coords[:,:,1]],order=1,mode='nearest',prefilter=False)
    if not np.isfinite(values).all():raise ValueError('Nonfinite source cross-section')
    return dict(offset_m=offsets,section_yx=coords,height_m=values,course_distance_m=d[chosen],course_indices=chosen),dict(
        status='RAW_SOURCE_SECTIONS_REQUIRE_VISUAL_GUIDANCE_REVIEW',section_count=count,eligible_candidates=len(candidates),sample_spacing_m=float(step_m),
        width_m=float(offsets[-1]-offsets[0]),tangent_span_m=float(tangent_span_m),full_bilinear_support=True,
        limitations=['Original elevations; no depression filling or bank-profile regularization.',
        'Crossings can include adjacent tributaries, farms, DSM canopy or structures; imagery review is required.',
        'Widths and tangent spans describe extraction geometry, not universal shaping parameters.'])
'''
before={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
t=s+new;after={n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
(p/'l3_plains_stage_v88.py').write_text(t,encoding='utf-8',newline='\n')
print('F88 source section extraction added; all inherited functions AST exact')
