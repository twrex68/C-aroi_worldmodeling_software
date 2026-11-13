"""Add an opt-in scalar-conditioned district carver to the current plains line.

REUSE CHECK: v129 network/dissect, existing seed/noise modules and the qualified
descriptor extractor. Old producer functions and default CLI stay unchanged.
The extension below has no Earth-array input or physical erosion time step.
"""
from pathlib import Path
import ast

EXTENSION = r'''


def carve_reference_district(base_m, authored_fixed=None, context_fixed=None,
                            outlets=None, targets=None, *, spacing_m=50., seed=0,
                            taper_m=1000., enabled=False):
    """Bounded procedural component, not scientific terrain acceptance.

    ALL districts require 7-15 qualified varied Earth landscapes and before/
    after morphology, topology and novelty review. Inputs are scalar targets,
    never Earth patches. Retain raw stages and explicit conditioning effects.
    The initial complete square-metric domain is limited to 262144 cells.
    """
    base = np.asarray(base_m)
    if not enabled:
        return base.copy(), {}, dict(enabled=False, terrain_changed=False)
    if base.ndim != 2 or base.dtype != np.float32 or not np.isfinite(base).all() or base.size > 262144 or min(base.shape) < 41:
        raise ValueError('Finite bounded float32 terrain with 1 km support required')
    if not np.isfinite(spacing_m) or spacing_m <= 0 or spacing_m > 50 or not (1000./spacing_m).is_integer():
        raise ValueError('Positive square metric support at most 50 m required')
    if type(seed) is not int or not np.isfinite(taper_m) or taper_m < spacing_m:
        raise ValueError('Explicit seed and physical context taper required')
    masks = [np.asarray(a) for a in (authored_fixed, context_fixed, outlets)]
    if any(m.shape != base.shape or m.dtype != bool for m in masks):
        raise ValueError('Registered boolean control masks required')
    authored, context, receiving = masks
    fixed = authored | context
    boundary = np.zeros(base.shape, bool); boundary[[0,-1],:] = True; boundary[:,[0,-1]] = True
    if not receiving.any() or not fixed[receiving].all() or (receiving & ~boundary).any() or not fixed[boundary].all():
        raise ValueError('Explicit fixed context boundary and receiving outlets required')
    keys = {'slope_p50_deg','slope_p90_deg','relief_1km_mw_m','structure_hurst'}
    if not isinstance(targets,dict) or set(targets) != keys or any(type(v) not in (int,float) or not np.isfinite(v) for v in targets.values()):
        raise ValueError('Only finite scalar conditioning targets accepted')
    if not (0 < targets['slope_p50_deg'] <= targets['slope_p90_deg'] < 90 and targets['relief_1km_mw_m'] > 0 and 0 < targets['structure_hurst'] < 1):
        raise ValueError('Unsupported slope, relief or roughness target')
    free = ~fixed
    if not free.any():
        raise ValueError('No editable component support')
    steps = int(1000 / spacing_m)
    full = ndimage.minimum_filter(free,size=steps+1,mode='constant',cval=0)
    grid = np.zeros(base.shape,bool); grid[::max(1,steps//4),::max(1,steps//4)] = True
    observed = full & grid
    if observed.sum() < 3:
        raise ValueError('Insufficient complete 1 km initialization support')
    noise = NZ.value_noise(base.shape,4000./spacing_m,seed,'district-initialization',
        octaves=6,persistence=2.**(-targets['structure_hurst'])).astype(float)
    relief = ndimage.maximum_filter(noise,size=steps+1)-ndimage.minimum_filter(noise,size=steps+1)
    amplitude = targets['relief_1km_mw_m'] / float(np.median(relief[observed]))
    taper = smoothstep(np.clip(ndimage.distance_transform_edt(free)*spacing_m/taper_m,0,1))
    initial = (base.astype(float)+noise*amplitude*taper).astype(np.float32)
    initial[fixed] = base[fixed]
    s = spacing_m/1000.
    geom = {k:np.full(base.shape,v) for k,v in dict(gyy=s,gxy=0.,gyx=0.,gxx=s,area_km2=s*s).items()}
    carved = initial.copy(); records = []
    # Existing multiscale dissection shares, stated as heuristic geometry only.
    for threshold, depth_share in ((1.0,.40),(.1,.15)):
        zf, receiver, distance, area = network(carved,geom,receiving,np.ones(base.shape))
        depth = targets['relief_1km_mw_m']*depth_share*taper
        width_px = np.maximum(1.,depth/(np.tan(np.radians(targets['slope_p50_deg']))*spacing_m))
        carved, channel, max_cut = dissect(carved,carved,area,receiver,depth,width_px,
            np.zeros(base.shape),threshold,1.,1.,fixed,np.zeros(base.shape,bool),1.)
        records.append(dict(initiation_area_km2=threshold,relief_depth_share=depth_share,
            channel_cells=int(channel.sum()),maximum_cut_m=max_cut))
    filled, _, _, _ = network(carved,geom,receiving,np.ones(base.shape))
    conditioned = np.asarray(filled).reshape(base.shape).astype(np.float32)
    conflict = conditioned[fixed] != base[fixed]
    # A feature conflict is a refusal, not permission to overwrite or clamp it.
    used_conditioning = not bool(conflict.any())
    result = conditioned if used_conditioning else carved.copy()
    g = [geom[k].astype(np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    raw_receiver, lengths = E5.steepest_receivers(result.astype(float).ravel(),receiving.ravel(),*g,*base.shape,False)
    raw_receiver = np.asarray(raw_receiver).reshape(base.shape)
    linked = raw_receiver.ravel() >= 0
    raw_downhill = bool(np.all(result.ravel()[linked] > result.ravel()[raw_receiver.ravel()[linked]]))
    terminals = (raw_receiver < 0) & ~receiving
    if not np.array_equal(result[fixed],base[fixed]):
        raise ValueError('Fixed control custody failed')
    correction = result.astype(float)-carved
    stages = dict(initial_m=initial,carved_m=carved,conditioning_delta_m=correction,
                  receiver=raw_receiver)
    report = dict(enabled=True,terrain_changed=not np.array_equal(result,base),
        method='scalar_conditioned_initialization_existing_multiscale_dissection',
        source_patch_inputs=False,seed=seed,seed_schema=SS.SEED_SCHEMA,
        realized_seed=SS.feature_seed(NZ.PROJECT_SEED,'noise-v1',seed,'district-initialization',0),
        targets=targets,spacing_m=spacing_m,initial_amplitude_m=amplitude,context_taper_m=taper_m,
        dissection=records,conditioning_applied=used_conditioning,
        conditioning_fixed_conflicts=int(conflict.sum()),conditioning_cells=int(np.count_nonzero(correction)),
        maximum_conditioning_raise_m=float(correction.max()),
        conditioning_volume_m3=float(correction.sum()*spacing_m**2),
        raw_interior_terminals=int(terminals.sum()),raw_edges_downhill=raw_downhill,
        fixed_cells=int(fixed.sum()),authored_fixed_cells=int(authored.sum()),
        context_boundary_is_authored_geography=False,physical_erosion_steps=0,
        component_drainage_pass=used_conditioning and not terminals.any() and raw_downhill,
        production_authorized=False,scientific_acceptance=False,novelty_qualified=False,
        required_recomputation=['hydrology','climate','refinement','joins','morphology','gis_export'])
    return result,stages,report
'''

def main():
    root=Path(__file__).resolve().parents[1]
    old=(root/'l3_plains_stage_v129.py').read_text(encoding='utf-8')
    new=old+EXTENSION
    prior=ast.parse(old); current=ast.parse(new)
    assert ast.dump(ast.Module(body=current.body[:-1],type_ignores=[]))==ast.dump(prior)
    assert current.body[-1].name=='carve_reference_district'
    target=root/'l3_plains_stage_v130.py'
    assert not target.exists()
    target.write_bytes(new.encode('utf-8'))

if __name__=='__main__':
    main()
