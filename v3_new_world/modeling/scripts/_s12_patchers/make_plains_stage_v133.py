"""Add receiving-feasible initialization and optional repair floor support.
REUSE CHECK: v130 initialization/dissection, v132 connectivity and E5 flood.
The lower envelope is a numerical feasibility bound, never final terrain.
Original functions remain available; the new constructor is opt-in only.
"""
from pathlib import Path
import ast

def main():
    root=Path(__file__).resolve().parents[1];old=(root/'l3_plains_stage_v132.py').read_text(encoding='utf-8')
    node=next(n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef) and n.name=='carve_reference_district')
    fresh=ast.get_source_segment(old,node).replace('def carve_reference_district(','def carve_reference_district_feasible(',1)
    needle='    initial = (base.astype(float)+noise*amplitude*taper).astype(np.float32)'
    replacement='''    requested_amplitude=amplitude
    ulp=float(np.spacing(np.float32(np.max(np.abs(base)))))
    numerical_drop=4*ulp
    weights=np.hypot(E5.D8_DY,E5.D8_DX).astype(float)
    guide=np.where(fixed,base.astype(float),-np.inf)
    feasible_floor=np.asarray(E5.fill_epsilon(guide,receiving,numerical_drop,weights,False)).reshape(base.shape)
    if not np.array_equal(feasible_floor[fixed],base[fixed]):
        raise ValueError('Fixed controls have no numerically descending receiving envelope')
    planned_cut=.55*targets['relief_1km_mw_m']*taper
    available=base.astype(float)-feasible_floor-planned_cut-8*ulp
    if np.any(available[free]<=0):
        raise ValueError('Prescribed receiving headroom cannot support the declared incision budget')
    desired=noise*amplitude*taper
    negative=free&(desired<0)
    amplitude_scale=min(1.,float(np.min(available[negative]/(-desired[negative])))) if negative.any() else 1.
    amplitude*=amplitude_scale
    initial = (base.astype(float)+noise*amplitude*taper).astype(np.float32)'''
    assert fresh.count(needle)==1;fresh=fresh.replace(needle,replacement)
    needle='        records.append(dict(initiation_area_km2=threshold,relief_depth_share=depth_share,'
    replacement='''        # Limit cumulative local incision before a receiving-level violation
        # exists. This bound retains the initial relief, not a flat spill fill.
        spent=(.40 if threshold==1.0 else .55)*targets['relief_1km_mw_m']*taper
        limit=(initial.astype(float)-spent).astype(np.float32)
        carved=np.maximum(carved,limit);carved[fixed]=base[fixed]
        records.append(dict(initiation_area_km2=threshold,relief_depth_share=depth_share,'''
    assert fresh.count(needle)==1;fresh=fresh.replace(needle,replacement)
    fresh=fresh.replace('receiver=raw_receiver)','receiver=raw_receiver,feasibility_floor_m=feasible_floor)',1)
    fresh=fresh.replace('targets=targets,spacing_m=spacing_m,initial_amplitude_m=amplitude,context_taper_m=taper_m,',
        'targets=targets,spacing_m=spacing_m,initial_amplitude_m=amplitude,context_taper_m=taper_m,\n        requested_initial_amplitude_m=requested_amplitude,amplitude_feasibility_scale=amplitude_scale,\n        receiving_feasibility_drop_m=numerical_drop,feasibility_floor_is_terrain=False,',1)
    pos=old.index('\ndef repair_district_connectivity(');prefix=old[:pos];body=old[pos:]
    body=body.replace('valley_slope_deg=None, enabled=False):','valley_slope_deg=None, enabled=False, floor_m=None):',1)
    needle='    z=src.astype(float);origin=z.copy();floor=origin-max_cut_m;floor[keep]=origin[keep]'
    replacement='''    z=src.astype(float);origin=z.copy();floor=origin-max_cut_m
    if floor_m is not None:
        supplied=np.asarray(floor_m,dtype=float)
        if supplied.shape!=src.shape or not np.isfinite(supplied).all() or np.any(supplied>origin):
            raise ValueError('Registered feasible lower envelope must not exceed input terrain')
        floor=np.maximum(floor,supplied)
    floor[keep]=origin[keep]'''
    assert body.count(needle)==1;body=body.replace(needle,replacement)
    needle='            z=np.minimum(z,np.maximum(widened.astype(float),floor))'
    replacement='''            if floor_m is None:
                z=np.minimum(z,np.maximum(widened.astype(float),floor))
            else:
                # Smoothly bound off-channel widening by available headroom;
                # do not clip a broad patch onto the feasibility envelope.
                available=origin-floor
                requested=np.maximum(0.,origin-widened.astype(float))
                safe=np.maximum(available,np.finfo(float).tiny)
                bounded=origin+available*np.expm1(-requested/safe)
                z=np.minimum(z,bounded)'''
    assert body.count(needle)==1;body=body.replace(needle,replacement)
    new=prefix+body+'\n\n'+fresh+'\n'
    a=ast.parse(old);b=ast.parse(new)
    assert ast.dump(ast.Module(body=a.body[:-1],type_ignores=[]))==ast.dump(ast.Module(body=b.body[:-2],type_ignores=[]))
    dest=root/'l3_plains_stage_v133.py';assert not dest.exists();dest.write_bytes(new.encode('utf-8'))
if __name__=='__main__':main()
