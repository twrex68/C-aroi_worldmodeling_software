"""Trace saved arrays without calling the channel or floodplain constructors."""
import sys
from collections import deque
import numpy as np
from scipy.ndimage import maximum_filter,minimum_filter,distance_transform_edt
from PIL import Image,ImageFont,ImageDraw


def route(z):
    h,w=z.shape
    ids=np.arange(z.size,dtype=np.int32).reshape(z.shape)
    result=ids.copy()
    best=np.zeros_like(z)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not (dy or dx):continue
            slope=(z-np.roll(z,(-dy,-dx),(0,1)))/np.hypot(dy,dx)
            keep=slope>best
            best[keep]=slope[keep]
            result[keep]=ids[keep]+dy*w+dx
    result[[0,-1]]=ids[[0,-1]]
    result[:,[0,-1]]=ids[:,[0,-1]]
    return result


def ends(r):
    t=r.ravel().copy()
    for _ in range(t.size.bit_length()):t=t[t]
    return t


def verify(z,free,distance,D,out,save,read,digest):
    sys.path.insert(0,str(D.parents[1]/'loop/canyon_references'))
    from measure import paint
    file=D/'build_r2/out/SURFACE.npz'
    base=route(z)
    original=ends(base)
    checks={}
    measures={}
    canvas=Image.new('RGB',(1354,1490),'#f6f4ed')
    pen=ImageDraw.Draw(canvas)
    def caption(x,y,text,size):
        pen.text((x,y),text,font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',size),fill='#173738')
    caption(24,12,'LP-E024   /   Rolling plain     •     32 km windows     •     50 m spacing     •     Northwest light',23)
    with np.load(file) as stored:
        for row,name in enumerate(['rolling','level']):
            d={k[len(name)+1:]:stored[k] for k in stored if k.startswith(name+'_')}
            y0,x0=d['origin']
            region=np.s_[y0:y0+641,x0:x0+641]
            old=z[region]
            axis=d['axis']
            a=tuple(axis.T)
            st=d['station']
            level=d['stage'][st]
            guide=d['guide']
            station_ids=(guide[:,0]+y0)*z.shape[1]+guide[:,1]+x0
            chain=np.r_[0.,np.cumsum(np.hypot(*np.diff(guide,axis=0).T))*50]
            stage=np.interp(d['control_m'],chain,old[tuple(guide.T)])
            checks[name+'_endpoints']=bool(np.array_equal(guide[[0,-1]],axis[[0,-1]]) and (np.max(abs(np.diff(axis,axis=0)),axis=1)==1).all())
            checks[name+'_route']=bool(np.array_equal(base.ravel()[station_ids[:-1]],station_ids[1:]))
            checks[name+'_levels']=bool(np.allclose(stage,d['stage'],rtol=0,atol=1.e-9) and np.all(np.diff(d['stage'])<0))
            checks[name+'_axis_bed']=bool(np.all(np.diff(d['ground'][a])<0) and np.array_equal(d['ground'][a],d['prior'][a]))
            checks[name+'_mask']=bool(free[region][d['editable']].all())
            m=measures[name]=dict(origin=d['origin'].tolist(),start=(axis[0]+d['origin']).tolist(),
                end=(axis[-1]+d['origin']).tolist(),length_km=float(d['along'][-1]/1000),
                fall_m=float(np.ptp(d['stage'])),area_km2=d['area'][[0,-1]].tolist())
            band=distance_transform_edt(~d['prior_wet'])*50.
            plain=(band>=200)&(band<=2400)&d['editable']
            m['plain_samples']=int(plain.sum())
            m['altered_plain']=int(((old!=d['ground'])&plain).sum())
            m['largest_change_m']=float(abs(d['ground']-old).max())
            arc=d['along'][st]
            bins=(arc//500).astype(int)
            reaches=np.arange(2,int(d['along'][-1]//500)-2)
            for key,label,wkey in [('initial','Initial','prior_wet'),('prior','Prior','prior_wet'),('ground','Rebuilt','wet')]:
                ground=d[key]
                w=d[wkey]
                tag=name+'_'+key
                dep=level[w]-ground[w]
                s=m[key]={}
                width=np.bincount(bins[w],minlength=reaches[-1]+1)[reaches]*5.
                mean=np.bincount(bins[w],weights=dep,minlength=reaches[-1]+1)[reaches]*5./width
                span=(maximum_filter(ground,5)-minimum_filter(ground,5))[plain]
                s.update(width_m=np.percentile(width,[10,50,90]).tolist(),depth_m=np.percentile(mean,[10,50,90]).tolist(),
                    width_sd=float(width.std()),depth_sd=float(mean.std()),volume_m3=float(dep.sum()*2500),
                    flat=int((span<.25).sum()),smooth=int((span<1.).sum()),relief_m=float(np.median(span)),
                    wet=int(w.sum()),max_depth=float(dep.max()))
                bare=np.array(paint(ground))
                s['brightness_span']=float(np.ptp(np.percentile(bare.mean(axis=2)[plain],[5,95])))
                above=np.array(paint(np.where(w,level,ground)))
                above[w]=np.rint([126,164,158]+np.clip(dep/5.,0,1)[:,None]*np.array([-65,-57,-38])).astype('uint8')
                prefix=('Level_' if row else '')+label+'_NW'
                Image.fromarray(bare).save(out/(prefix+'.png'))
                Image.fromarray(above).save(out/(prefix+'_Water.png'))
                if key=='initial':continue
                left=24 if key=='prior' else 689
                top=94+row*703
                caption(left,top-35,('Rolling reach' if not row else 'Low-gradient reach')+
                    ('    /    C-046' if key=='prior' else '    /    C-047'),20)
                canvas.paste(Image.fromarray(above),(left,top))
                checks[tag+'_fixed']=bool(np.all(old[~d['editable']]==ground[~d['editable']]) and
                                         not w[~d['editable']].any())
                checks[tag+'_bed']=bool((dep>0).all() and w[a].all())
                # Walk wet cells upstream from the sole prescribed outlet.
                seen=np.zeros_like(w)
                end=tuple(axis[-1])
                seen[end]=True
                q=deque([end])
                while q:
                    i,j=q.popleft()
                    for r in range(i-1,i+2):
                        for c in range(j-1,j+2):
                            if w[r,c] and not seen[r,c] and level[r,c]>=level[i,j]:
                                seen[r,c]=True
                                q.append((r,c))
                s['disconnected']=int((w&~seen).sum())
                checks[tag+'_water']=not s['disconnected']
                model=z.copy()
                model[region]=np.where(w,level,ground)
                rec=route(model)
                if key=='ground':
                    from trace_network import verify_graph
                    verify_graph(d,base,rec,model,region,w,m,checks,name,above,out,prefix)
                s['receivers_changed']=int((rec!=base).sum())
                # Bind only verified wet cells to the outlet. Check the next
                # dry step and trace to actual panel exits or old sinks.
                outlet=station_ids[-1]
                edge=base.flat[outlet]
                checks[tag+'_exit']=bool(rec.flat[outlet]==edge and edge!=outlet and
                    model.flat[edge]<model.flat[outlet])
                rec[region][seen]=outlet
                rec.flat[outlet]=edge
                destinations=ends(rec)
                s['changed_terminals']=int(np.count_nonzero(destinations!=original))
                checks[tag+'_destinations']=not s['changed_terminals']
                checks[tag+'_perimeter']=bool(np.array_equal(rec[:2],base[:2]) and
                    np.array_equal(rec[-2:],base[-2:]) and np.array_equal(rec[:,:2],base[:,:2]) and
                    np.array_equal(rec[:,-2:],base[:,-2:]))
            from diagnostics import readout
            from transfer import source,original_mask
            with source(D,digest) as archive:
                parent={k[len(name)+1:]:archive[k] for k in archive if k.startswith(name+'_')}
            m['terrain']=readout(d,d['wet'],region,None,parent)
            checks[name+'_same_river']=all(np.array_equal(parent[k],d[k]) for k in ('wet','axis','stage','watershed','station')) and np.array_equal(parent['ground'][d['wet']],d['ground'][d['wet']])
            checks[name+'_same_ground_outside']=np.array_equal(parent['ground'][~d['mobile']],d['ground'][~d['mobile']])
            checks[name+'_edits_permitted']=bool(free[region][d['mobile']].all())
            m['volume_ratio']=m['ground']['volume_m3']/m['prior']['volume_m3']
            checks[name+'_volume']=abs(m['volume_ratio']-1)<.10
            from bends import measure
            mask=d['mobile']
            from rib_check import locations
            m['pairs']={k:locations(g) for k,g in [('prior',parent),('final',d)]}
            m['angles']={k:measure(g,mask) for k,g in [('prior',parent),('final',d)]}
            t=m['terrain']
            checks[name+'_relief']=abs(t['final']['editable']['relief_m']/t['prior']['editable']['relief_m']-1)<.05
            checks[name+'_retained_scope']=bool(np.array_equal(mask,original_mask(D,name,digest)) and parent['mobile'][mask].all())
            m['added_cells']=int((mask&~parent['mobile']).sum())
            m['expanded_area']=readout(dict(d,mobile=parent['mobile']),d['wet'],region,None,parent)
            t=m['expanded_area']
            checks[name+'_core_relief']=abs(t['final']['editable']['relief_m']/t['prior']['editable']['relief_m']-1)<.05
    canvas.save(out/'COMPARISON.png')
    claim=dict(candidate='C-047',changed='Reform parallel incisions and round angular junction approaches on the original footprint.',
        expect_visible=[dict(where='Low-gradient reach',what='Fewer short straight cuts and parallel grooves.')],
        expect_measured=[dict(measure=k+' paired hollow samples',parent=v['pairs']['prior']['samples'],candidate=v['pairs']['final']['samples']) for k,v in measures.items()],
        protected_kept=['Saved protected terrain','Panel drainage terminals'],
        not_claimed='Physical calibration, full district dispatch or final river locations.',plate_sha256=digest(out/'COMPARISON.png'))
    save('CLAIMS.json',claim)
    saved=read(out/'CLAIMS.json')
    supported=all(item['candidate']==v['pairs']['final']['samples'] and item['parent']==v['pairs']['prior']['samples']
                  for item,v in zip(saved['expect_measured'],measures.values()))
    failed=[k for k,v in checks.items() if not v]
    save('VERIFY.json',dict(candidate='C-047',passed=not failed,checks=checks,measures=measures,
         claims_supported=supported,surface_sha256=digest(file),claims_sha256=digest(out/'CLAIMS.json'),
         summary='Both local transfer tests passed fixed controls.' if not failed else ', '.join(failed),tokens=0))
