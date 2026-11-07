"""REUSE CHECK: F73 target whole-core ownership/physical sampler; approved
source_extent_proposal r2; source-repetition inspector22. Extend the existing
parameterized placement, not a new terrain pipeline. Track actual source spatial
support, not rotation identities. F73 remains the exact default path.
All terrain families require 6-12 qualified varied GIS/image comparisons before
and after shaping. Distinct source support is not final no-copy acceptance.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v73.py').read_text(encoding='utf-8')
tree=ast.parse(s);n=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='prepare_earth_target_neighbourhoods')
lines=s.splitlines(keepends=True);old=''.join(lines[n.lineno-1:n.end_lineno]);new=old.replace('def prepare_earth_target_neighbourhoods','def prepare_distinct_earth_target_neighbourhoods',1)
new=new.replace("    if any(b['height_m'].shape!=banks[0]['height_m'].shape or b['step_m']!=banks[0]['step_m'] for b in banks):raise ValueError('Common sampled bank support required')\n    sh,sw=banks[0]['height_m'].shape;step=float(banks[0]['step_m'])", "    from scipy.signal import fftconvolve\n    if any(b['step_m']!=banks[0]['step_m'] for b in banks):raise ValueError('Common sampled bank spacing required')\n    sh=sw=240;step=float(banks[0]['step_m'])\n    if step!=25. or any(min(b['height_m'].shape)<240 for b in banks):raise ValueError('Approved physical source support required')")
a=new.index('    differences=np.zeros((4,h,w));uses=');b=new.index('        rows=np.arange(y0-2,y1+2)',a)
new=new[:a]+'''    # Resolve final target ownership first; only the retained donor footprint
    # counts toward source reuse. This is the same whole-core/nearest rule.
    for record in records:
        y0,y1,x0,x1=record['bbox_yxyx'];cy,cx=record['centre_yx'];uid=record['unit_id']
        sl=np.s_[y0:y1,x0:x1];ys=np.arange(y0,y1)[:,None];xs=np.arange(x0,x1)[None,:]
        distance=((ys-cy)*dy)**2+((xs-cx)*dx[y0:y1,None])**2
        take=free[sl]&((core_owner[sl]==uid)|((core_owner[sl]==0)&(distance<best[sl])))
        owner[sl][take]=uid;best[sl][take]=distance[take]
    differences=np.zeros((4,h,w));uses=np.zeros(len(banks),int);used={}
    spatial=[np.zeros(b['height_m'].shape,np.uint16) for b in banks]
    turns=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    rng=SS.rng(SEED,'earth-distinct-source-placement',feature_key)
    for i,record in enumerate(records):
        y0,y1,x0,x1=record['bbox_yxyx'];cy,cx=record['centre_yx'];uid=i+1
        sl=np.s_[y0:y1,x0:x1];take=owner[sl]==uid
        choices=[i] if record['complete_core'] else range(len(banks))
        candidates=[];footprints=[]
        sy,sx=np.nonzero(take);ty=y0+sy;tx=x0+sx
        target=np.column_stack(((tx-cx)*dx[ty],-(ty-cy)*dy))
        local=base[sl].astype(float);tg=np.array([np.mean(np.diff(local,axis=1)/dx[y0:y1,None]),-np.mean(np.diff(local,axis=0))/dy])
        for quarter,r in enumerate(turns):
            mapped=target@r.T+np.array([(sw-1)*step*.5,-(sh-1)*step*.5])
            iy=np.rint(-mapped[:,1]/step).astype(int);ix=np.rint(mapped[:,0]/step).astype(int)
            if np.any(iy<1) or np.any(ix<1) or np.any(iy>=sh-1) or np.any(ix>=sw-1):raise ValueError('Retained source footprint leaves sampling collar')
            footprint=np.zeros((sh,sw),bool);footprint[iy,ix]=True
            # One-pixel expansion conservatively contains the physical target
            # sample polygons (cardinal pitch <=25m, rigid transform). It is a
            # reuse diagnostic, never a claim of exact area intersections.
            footprint=ndimage.binary_dilation(footprint,structure=np.ones((3,3),bool));footprints.append(footprint)
            for bi in choices:
                whole=np.asarray(banks[bi]['height_m'],float)
                overlap=np.rint(fftconvolve((spatial[bi]>0).astype(float),footprint[::-1,::-1],mode='valid')).astype(np.int64)
                if record['complete_core']:
                    oy,ox=map(int,banks[bi]['accepted_window_yx'])
                else:
                    indices=np.flatnonzero(overlap==overlap.min());pick=int(indices[int(rng.integers(len(indices)))])
                    oy,ox=np.unravel_index(pick,overlap.shape)
                z=whole[oy:oy+sh,ox:ox+sw]
                if z.shape!=(sh,sw) or not np.isfinite(z).all():raise ValueError('Source window qualification')
                sg=np.array([np.mean(np.diff(z,axis=1))/step,-np.mean(np.diff(z,axis=0))/step])
                candidates.append((int(overlap[oy,ox]),int(uses[bi]),float(np.sum((r.T@sg-tg)**2)),float(rng.random()),bi,quarter,int(oy),int(ox)))
        overlap_cells,_,cost,_,bi,quarter,oy,ox=min(candidates)
        used[(bi,quarter)]=used.get((bi,quarter),0)+1;bank=banks[bi];z=np.asarray(bank['height_m'][oy:oy+sh,ox:ox+sw],float);r=turns[quarter]
        footprint=footprints[quarter];spatial[bi][oy:oy+sh,ox:ox+sw]+=footprint
        record.update(source_window_yx=[oy,ox],source_reused_support_cells=overlap_cells,source_support_cells=int(footprint.sum()),source_full_shape=list(bank['height_m'].shape))
''' +new[b:]
a=new.index('        sl=np.s_[y0:y1,x0:x1];ys=',new.index('        sampled,sampling='));b=new.index('        grad=',a)
new=new[:a]+"        texture[sl][take]=(sampled[1:-1,1:-1]-np.mean(z))[take]\n"+new[b:]
new=new.replace("        status='ACTUAL_TARGET_SOURCE_CONTEXT_NOT_TERRAIN'","        status='DISTINCT_SOURCE_TARGET_CONTEXT_NOT_TERRAIN',source_spatial_uses=[dict(reference_id=banks[i]['id'],used_support_cells=int(np.sum(v>0)),reused_support_cells=int(np.sum(v>1)),maximum_use=int(v.max())) for i,v in enumerate(spatial)]")
# The old function remains literally intact; the new opt-in calls the same
# sampler, seed module, context coverage rule and gradient assembly.
t=s[:]+ '\n\n'+new+'\n'
funcs=lambda text:{n.name:ast.dump(n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t);assert all(after[k]==v for k,v in before.items())
(p/'l3_plains_stage_v74.py').write_text(t,encoding='utf-8',newline='\n')
print('F74 inherited functions unchanged; distinct-support opt-in installed')
