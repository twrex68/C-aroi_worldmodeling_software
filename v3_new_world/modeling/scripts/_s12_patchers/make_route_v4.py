"""Extend route3's level-pool equation for explicit transient storage.
REUSE CHECK: route3 lake_level_pool already solves dS/dt=I-E-Q implicitly,
but its periodic above-sill S=A*h cannot represent empty below-sill storage.
This opt-in mathematical qualification retains all old routines exactly.
No depression hierarchy, climate input, new pond or terrain is inferred.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'cearoi_route_v3.py').read_text(encoding='utf-8')
helper='''

def qualify_transient_level_pool(level_m, storage_m3, net_input_m3,
                                 duration_s, *, sill_m, outlet_width_m,
                                 coefficient_m05_per_s, initial_storage_m3,
                                 substeps, connected_pool_verified=False):
    """Experimental explicit-storage form of the existing level-pool equation.

    NOT a depression-hierarchy or actual-terrain routing admission. Caller
    must demonstrate one connected pool at the represented stages; a flooded
    multi-pit envelope is insufficient. All terrain subclasses retain their
    varied GIS/imagery, bank, authored-feature and final morphology gates.
    Geometry is a monotone stage-storage table; no default climate, sill,
    width, loss, initial state or perpetual-water assumption is supplied.
    """
    level=np.asarray(level_m,float);volume=np.asarray(storage_m3,float)
    inputs=np.asarray(net_input_m3,float);duration=np.asarray(duration_s,float)
    if connected_pool_verified is not True:raise ValueError('Connected stage-storage geometry unqualified')
    if level.ndim!=1 or len(level)<2 or volume.shape!=level.shape or inputs.ndim!=1 or duration.shape!=inputs.shape:raise ValueError('Storage registration')
    if not all(np.isfinite(x).all() for x in (level,volume,inputs,duration)):raise ValueError('Finite storage inputs required')
    if volume[0]!=0 or np.any(np.diff(volume)<=0) or np.any(np.diff(level)<=0) or np.any(duration<=0):raise ValueError('Strict stage-storage table and positive durations required')
    if not np.isfinite(sill_m) or not level[0]<=sill_m<=level[-1]:raise ValueError('Sill must lie within verified geometry')
    if not np.isfinite(initial_storage_m3) or not 0<=initial_storage_m3<=volume[-1]:raise ValueError('Explicit initial storage within geometry required')
    if not np.isfinite(outlet_width_m) or outlet_width_m<0 or not np.isfinite(coefficient_m05_per_s) or coefficient_m05_per_s<=0:raise ValueError('Explicit outlet parameters required')
    if type(substeps) is not int or substeps<1:raise ValueError('Positive integer substeps required')
    state=float(initial_storage_m3);outflow=[];history=[state];levels=[float(np.interp(state,volume,level))];unmet=[];errors=[]
    for incoming,seconds in zip(inputs,duration):
        phase_out=phase_unmet=0.;start=state;dt=seconds/substeps
        for _ in range(substeps):
            available=state+incoming/substeps
            if available<0:
                phase_unmet-=available;state=0.;continue
            def flux(v):
                h=float(np.interp(v,volume,level))-sill_m
                return coefficient_m05_per_s*outlet_width_m*max(0.,h)**1.5
            # No extrapolation beyond measured banks, including high inflow.
            if available>volume[-1]+dt*flux(volume[-1]):raise ValueError('Water exceeds verified bank/stage coverage')
            lo=0.;hi=min(available,float(volume[-1]))
            for _ in range(80):
                mid=.5*(lo+hi)
                if mid+dt*flux(mid)>available:hi=mid
                else:lo=mid
            state=.5*(lo+hi);phase_out+=dt*flux(state)
        error=start+incoming+phase_unmet-phase_out-state
        if abs(error)>1e-8*max(1.,abs(start)+abs(incoming)+phase_out):raise RuntimeError('Unrescaled water conservation failed')
        outflow.append(phase_out);unmet.append(phase_unmet);errors.append(error);history.append(state);levels.append(float(np.interp(state,volume,level)))
    return dict(outflow_m3=np.asarray(outflow),storage_m3=np.asarray(history),level_m=np.asarray(levels),unmet_loss_m3=np.asarray(unmet),mass_error_m3=np.asarray(errors)),dict(
        status='TRANSIENT_LEVEL_POOL_EQUATION_QUALIFICATION_NOT_TERRAIN',periodic_rescaling=False,initial_storage_m3=float(initial_storage_m3),
        maximum_mass_error_m3=float(max(abs(np.asarray(errors)),default=0.)),substeps=substeps,below_sill_storage_m3=float(np.interp(sill_m,level,volume)),
        limitations=['Connected multi-pit filling/merging requires a verified hierarchy; this isolated-pool kernel does not supply one.',
        'Net inputs require separate catchment/climate/loss validation; dry phases do not create negative water storage.',
        'Outlet law and widths require site/class qualification; no shallow pool or authored-feature change is approved.'])
'''
text=old+helper;ast.parse(text);fa=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
a,b=fa(old),fa(text);assert all(b[k]==v for k,v in a.items());dest=p/'cearoi_route_v4.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
