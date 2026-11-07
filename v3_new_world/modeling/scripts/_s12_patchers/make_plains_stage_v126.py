"""F125 continuation: carry accepted soft heights into the existing join.
REUSE CHECK: searched plains line for profile/height weights. F85/F125
fit_earth_receiving_profile fits 1D heights but forces strict bed order;
F125 join_earth_gradients fits only slopes. Extend its existing normal
equations, not a second fitter, and retain default arithmetic exactly.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v125.py').read_text(encoding='utf-8');start=old.index('def join_earth_gradients(');end=old.index('\ndef _downhill_gradient_fit(',start);part=old[start:end]
def replace(a,b):
 global part
 assert part.count(a)==1,a
 part=part.replace(a,b)
replace('bounded_constraints=False, observed_edges_only=False):','bounded_constraints=False, observed_edges_only=False, profile_guide_m=None, profile_weight=None):')
replace("    if not v.any() or not np.isfinite(base[v]).all():raise ValueError('Join valid heights')", """    if not v.any() or not np.isfinite(base[v]).all():raise ValueError('Join valid heights')
    # ALL terrain subclasses start and finish with 6-12 varied fine GIS/image
    # examples. Accepted regional profiles remain SOFT evidence; they cannot
    # overwrite authored heights or impose universally downhill bed steps.
    # Explicit weights must be qualified with banks/detail on the actual unit.
    profile_active=False;profile_used=None
    if (profile_guide_m is None)!=(profile_weight is None):raise ValueError('Profile values and weights required together')
    if profile_guide_m is not None:
        pg=np.asarray(profile_guide_m,dtype=float);pw=np.asarray(profile_weight,dtype=float)
        if pg.shape!=base.shape or pw.shape!=base.shape:raise ValueError('Profile registration')
        if not np.isfinite(pw).all() or np.any(pw<0):raise ValueError('Finite nonnegative profile weights required')
        profile_used=pw>0
        if np.any(profile_used&~v) or not np.isfinite(pg[profile_used]).all():raise ValueError('Profile evidence outside known support')
        profile_active=bool(profile_used.any())
        if profile_active and (rectangular_direct or rectangular_bounded or bounded_constraints):raise ValueError('Soft profiles require ordinary graph assembly')""")
replace("    if np.any(diagonal<=0):raise ValueError('Isolated free join node')", """    if np.any(diagonal<=0):raise ValueError('Isolated free join node')
    if profile_active:
        pf=profile_used.ravel()&free.ravel();ii=lookup[pf]
        np.add.at(diagonal,ii,pw.ravel()[pf])
        np.add.at(rhs,ii,pw.ravel()[pf]*(pg.ravel()[pf]-bf[pf]))""")
replace("    if preconditioner_report is not None:report['gradient_preconditioner']=preconditioner_report", """    if profile_active:
        after=result[profile_used]-pg[profile_used];before=base[profile_used]-pg[profile_used]
        report['soft_profile']=dict(observed_nodes=int(profile_used.sum()),
            held_observation_nodes=int((profile_used&fixed).sum()),
            error_energy_before=float(np.dot(pw[profile_used],before**2)),
            error_energy_after=float(np.dot(pw[profile_used],after**2)),
            maximum_residual_m=float(np.max(abs(after))),
            exact_height_constraints_added=0,bed_order_constraints_added=0,
            production_weight_calibration_admitted=False)
    if preconditioner_report is not None:report['gradient_preconditioner']=preconditioner_report""")
text=old[:start]+part+old[end:];ast.parse(text);fn=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)};aa,bb=fn(old),fn(text);assert all(v==bb[k] for k,v in aa.items() if k!='join_earth_gradients');dest=p/'l3_plains_stage_v126.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
