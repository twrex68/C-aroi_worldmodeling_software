"""Stamp adapter, explicitly separate from the reusable valley operator."""
import sys

from time import perf_counter
import numpy as np
from scipy.ndimage import distance_transform_edt


def build(g):
    t=perf_counter()
    p,stamp,z,pins,core,ns,ew,codes,wet=[g[k] for k in ('p','stamp','z','pins','core','ns','ew','codes','wet')]
    h,w=z.shape[1:]
    dx=ew[core[0]]
    lo=p[stamp].min(0)-1
    shape=tuple((p[stamp].max(0)-lo+2)*[h,w])
    H,W=shape
    active=np.zeros(shape,bool)
    base=np.zeros(shape)
    fixed=np.zeros(shape,bool)
    code=np.zeros(shape,int)
    def box(k):
        y,x=(p[k]-lo)*[h,w]
        return np.s_[y:y+h,x:x+w]
    for k in np.flatnonzero(stamp):
        sl=box(k)
        base[sl]=g['prior'][k]
        fixed[sl]=pins[k]
        code[sl]=g['pcodes'][k]
        active[sl]=True
    dist=distance_transform_edt(active,sampling=(ns,dx))
    domain=dist>250.


    if g['job']=='trace':
        g['diagnostic_codes']=code
        from census import diagnose
        return diagnose(g,base,active,domain,fixed,(ns,dx))
    peak=z[core]
    # Retain upper bounds along inherited spill drainage paths and inlets.
    oldpaths=(active&~domain)|fixed
    shifts=np.array([0,-W,W,-1,1,-W-1,-W+1,W-1,W+1])
    from world_model.evidence.m13.spine import sheet
    from world_model.production_research.valley_refinement import round_banks
    from world_model.production_research.uplift_valley import transfer
    from survey import report, long_paths
    older=base.copy()
    for k in np.flatnonzero(stamp):older[box(k)]=g['older'][k]
    panels=[('01    C-026',older),('02    C-028',base)]
    to=np.arange(base.size).reshape(base.shape)
    to[domain]+=shifts[code[domain]]
    sha=g['digest'](g['module'])
    tests=g['read'](g['D']/('trial_'+g['version'])/'out/TESTS.json')
    assert tests['source']==sha and len(tests['result'])==18
    assert tests['dependency']==g['digest'](g['module'].with_name('valley_refinement.py'))
    assert tests['water']==g['digest'](g['module'].with_name('upper_valley.py'))
    second=g['version']=='r2'
    folder=g['D']/('bed_r2' if second else 'carve_r1')/'out'
    pair=g['read'](folder/'REPLAY.json')
    assert pair['source']==sha and pair['adapter']==g['digest'](g['D']/('bed_replay.py' if second else 'replay.py'))
    control=pair.get('control',pair)
    assert control['initial_control_exact'] and control['final_control_exact']
    delta=np.zeros_like(base)
    influence=np.zeros_like(base)
    with np.load(g['checked'](folder/'CHANGE.npz',pair['change_sha'])) as f:
        np.testing.assert_array_equal(p[stamp],f['native'])
        for k,a,b in zip(np.flatnonzero(stamp),f['delta'],f['influence']):
            delta[box(k)]=a
            influence[box(k)]=b
    if second:
        from world_model.production_research.bed_uplift import replace_structure
        assert pair['bed']==g['digest'](g['module'].with_name('bed_uplift.py'))
        delta=replace_structure(older+delta,older,(ns,dx))
    raw,stats,floor=transfer(base,to,domain&~fixed,(ns,dx),older,delta,influence)
    if g['version']=='r3':
        from world_model.production_research.tributary_uplift import tributary_grade
        stats['tributary']=g['digest'](g['module'].with_name('tributary_uplift.py'))
        assert stats['tributary']==tests['tributary']
        raw=tributary_grade(base,to,domain&~fixed,(ns,dx),older,raw,floor)
        stats['max_change_m']=float(abs(raw-base).max())
        stats['changed']=int((raw!=base).sum())
    stats['monitor']=g['digest'](g['module'].with_name('valley_monitor.py'))
    stats['paired_change']=pair['change_sha']
    fixed|=floor&active
    oldpaths|=fixed
    u=np.flatnonzero(oldpaths)
    shifts=np.array([0,-W,W,-1,1,-W-1,-W+1,W-1,W+1])
    while len(u):
        v=u+shifts[code.ravel()[u]]
        u=v[domain.ravel()[v]&~oldpaths.ravel()[v]]
        oldpaths.ravel()[u]=True

    def audit(value):
        return report(value,active,domain&~fixed,(ns,dx))
    stages=dict(parent=audit(base),proposal=audit(raw))
    stats['source']=sha
    stats['changed_proposal']=stats.pop('changed')
    body=raw.copy()
    body[domain]=np.clip(body[domain],245,peak-.5)
    body[fixed]=base[fixed]
    body[~domain]=base[~domain]
    formed=perf_counter()
    graded=perf_counter()
    from world_model.evidence.ht35.landform import neighbors
    sys.path.insert(0,str(g['E']/'hm33'))
    from world_model.evidence.ht35.routing import fill,direction
    work=z.copy()
    for k in np.flatnonzero(stamp):work[k]=body[box(k)]
    valid=np.ones_like(wet)
    nb=neighbors(p)
    final=fill(work,valid,wet,nb,ns,ew)
    # A fixed upstream height only needs an outlet below it. Use the
    # provisional fill to stop each constraint at the first working exit.
    provisional=base.copy()
    for k in np.flatnonzero(stamp):provisional[box(k)]=final[k]
    cap=np.full(base.size,np.inf)
    mask=fixed|(active&~domain)
    start=np.flatnonzero(mask&(provisional>base))
    cap[start]=base.ravel()[start]
    ordered=np.flatnonzero(oldpaths)
    for i in ordered[np.argsort(-base.ravel()[ordered])]:
        if cap[i]==np.inf:continue
        j=i+shifts[code.ravel()[i]]
        if not domain.ravel()[j]:continue
        level=max(base.ravel()[j],cap[i]-.004)
        if provisional.ravel()[j]>level:
            cap[j]=min(cap[j],level)
    cap=cap.reshape(base.shape)
    limited=np.minimum(body,cap)
    stages["limited"]=audit(limited)
    # Apply bank easing once, with all imposed floor heights visible.
    body=round_banks(limited,domain&~fixed,(ns,dx))
    body[domain]=np.maximum(body[domain],245)
    stats['bank_changes']=int((limited!=body).sum())
    body[fixed]=base[fixed]
    body[~domain]=base[~domain]
    stats['control_starts']=int(start.size)
    stats['capped']=int(np.isfinite(cap).sum())
    for k in np.flatnonzero(stamp):work[k]=body[box(k)]
    final=fill(work,valid,wet,nb,ns,ew)
    if (final[pins]!=z[pins]).any() or (final[~stamp]!=z[~stamp]).any():
        # At a perimeter re-entry, the parent path is an exact feasible
        # bound. Log use of this fallback separately.
        stats['fallback']=True
        body[oldpaths]=np.minimum(body[oldpaths],base[oldpaths])
        for k in np.flatnonzero(stamp):work[k]=body[box(k)]
        final=fill(work,valid,wet,nb,ns,ew)
    stages["banks"]=audit(body)
    dest=direction(final,valid,wet,nb,ns,ew)
    mapped=base.copy()
    for k in np.flatnonzero(stamp):mapped[box(k)]=final[k]
    stages['routed']=audit(mapped)
    from census import diagnose
    g['diagnostic_codes']=code
    pinmask=np.zeros_like(active)
    for k in np.flatnonzero(stamp):pinmask[box(k)]=pins[k]
    diagnose(g,base,active,domain,pinmask,(ns,dx),mapped)
    stats['floor_changes']=int((mapped[floor]!=base[floor]).sum())
    assert stats['floor_changes']==0,stats
    from scipy.ndimage import gaussian_filter
    def detail(a,s):
        return a-gaussian_filter(a,s/np.array([ns,dx]))
    from scipy.ndimage import distance_transform_edt as edt
    distance=edt(~floor,sampling=(ns,dx))
    walls=(distance>=350)&(distance<1150)&domain&~fixed
    stats['wall_count']=int(walls.sum())
    stats['wall_rms_m']={str(s):[float(np.mean(detail(a,s)[walls]**2)**.5)
        for a in (older,base,mapped)] for s in (90,180,350)}
    g['save']('STAGES.json',stages)
    after=code.copy()
    for k in np.flatnonzero(stamp):after[box(k)]=dest[k]
    # Negative control used by the readback only, never by the constructor.
    rejected=g['checked'](g['E']/'wall27/build_r3/out/SURFACE.npz','1e2dc904c5d6936874b2357e418a0049529fa4bef552d56775f84fdb3e6f6077')
    bad=base.copy()
    with np.load(rejected) as f:
        np.testing.assert_array_equal(f['native'],p[stamp])
        for k,values in zip(np.flatnonzero(stamp),f['height']):bad[box(k)]=values
    g['rejected']=bad
    long_paths(g,base,mapped,code,after,active,(ns,dx))
    sheet(g,panels+[('03    C-031 after routing',mapped)],dx,ns,'CONTOURS')
    done=perf_counter()
    out=g['out']
    values=final[stamp]
    g['save']('BUILD.json',dict(**stats,formed_s=formed-t,erosion_s=graded-formed,routing_s=done-graded,
        peak=float(final.max()),fixed_error=float(abs(final[pins]-z[pins]).max()),fixed_changes=int((final[pins]!=z[pins]).sum()),
        changed_elsewhere=int((final[~stamp]!=z[~stamp]).sum()),changed=int((values!=z[stamp]).sum()),
        rerouted=int((codes!=dest).sum()),repair_max=float((final-work).max()),filled_over_1=int((final-work>1).sum())))
    np.savez_compressed(out/'SURFACE.npz',height=values,codes=dest[stamp],native=p[stamp],prior=z[stamp],before=work[stamp],
        structure=np.stack([raw[box(k)] for k in np.flatnonzero(stamp)]),pins=pins[stamp],outside_directions=dest[~stamp],
        parent_sha256=g['digest'](g['src']),ns=ns,ew=ew[stamp])

























