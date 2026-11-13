"""Use local negative-excursion bounds instead of suppressing all relief.
REUSE CHECK: v134 feasible constructor and its existing exponential widening
bound; preserve all other producer functions, routing and cut limits.
"""
from pathlib import Path
import ast

def main():
    root=Path(__file__).resolve().parents[1]
    old=(root/'l3_plains_stage_v134.py').read_text(encoding='utf-8')
    before='''    negative=free&(desired<0)
    amplitude_scale=min(1.,float(np.min(available[negative]/(-desired[negative])))) if negative.any() else 1.
    amplitude*=amplitude_scale
    initial = (base.astype(float)+noise*amplitude*taper).astype(np.float32)'''
    after='''    perturbation=desired.copy()
    perturbation[free]=local_receiving_perturbation(desired[free],available[free])
    initial = (base.astype(float)+perturbation).astype(np.float32)'''
    assert old.count(before)==1;new=old.replace(before,after)
    new=new.replace('requested_initial_amplitude_m=requested_amplitude,amplitude_feasibility_scale=amplitude_scale,',
        '''requested_initial_amplitude_m=requested_amplitude,amplitude_feasibility_scale=1.,
        receiving_bound_method='local_negative_exponential',
        negative_excursion_cells=int(np.count_nonzero(free&(desired<0))),
        maximum_initial_upward_adjustment_m=float(np.max(perturbation-desired)),
        mean_initial_upward_adjustment_m=float(np.mean((perturbation-desired)[free])),
        retained_perturbation_rms_ratio=float(np.linalg.norm(perturbation[free])/np.linalg.norm(desired[free])),''',1)
    new=new.replace('receiver=raw_receiver,feasibility_floor_m=feasible_floor)',
        'receiver=raw_receiver,feasibility_floor_m=feasible_floor,\n                  requested_initial_delta_m=desired,initial_bound_adjustment_m=perturbation-desired)',1)
    new+='''

def local_receiving_perturbation(desired_m, available_m):
    """Smooth one-sided geometric bound; no physical erosion interpretation.

    Positive excursions and unrelated cells remain unchanged. Negative ones
    approach their local headroom asymptotically, without a clipped plateau.
    Finite-precision saturation at -headroom is covered by the caller's explicit
    numerical reserve. The same exponential bound already limits widening.
    """
    desired=np.asarray(desired_m,dtype=float);available=np.asarray(available_m,dtype=float)
    if (desired.shape!=available.shape or not np.isfinite(desired).all()
            or not np.isfinite(available).all() or np.any(available<=0)):
        raise ValueError('Finite registered perturbations and positive local headroom required')
    result=desired.copy();negative=desired<0
    result[negative]=available[negative]*np.expm1(desired[negative]/available[negative])
    return result
'''
    a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)}
    b={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
    assert all(b[k]==v for k,v in a.items() if k!='carve_reference_district_feasible')
    target=root/'l3_plains_stage_v135.py';assert not target.exists();target.write_bytes(new.encode('utf-8'))
if __name__=='__main__':main()
