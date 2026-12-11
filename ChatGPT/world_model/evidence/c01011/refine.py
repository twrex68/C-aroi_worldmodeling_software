"""Refine the saved valley walls at the inherited age and refresh finite-water storage."""
import importlib.util
import json
import sys
import subprocess
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, laplace
HERE=Path(__file__).resolve().parent
LEGACY=HERE.parent/'c00309'
sys.path.insert(0,str(LEGACY))
from last_two import read_checkpoint,publish,partition,declared,write,dispatch,file_identity,hydraulic_witnesses
from spill_cache import CachedPartition
from world_model import terrain_basins
L=HERE.parent.parent/'loop'
sys.path.insert(0,str(L/'canyon_references'))
def read(p):return json.loads(p.read_bytes())
def trace(rec,ports,head):
    result=[];seen=set();n=int(head)
    while n not in seen:
        result.append(n);seen.add(n)
        if ports.flat[n] or rec[n]==n:break
        n=int(rec[n])
    return np.array(result)
def main(a):
    assert declared.record()['declaration']['no_world_region']
    parent=HERE.parent/'c00810/candidate_r2/out'
    latest='LATEST-COMPLETE-50m.npz'
    plan=read(HERE/'FIX.json')
    identity=file_identity(parent/latest)
    steps=read(parent/'STEPS.json')
    assert identity==steps[-1]['checkpoint']['identity'] and identity['sha256']==plan['parent_sha']
    spec=importlib.util.spec_from_file_location('world_model.cached_candidate_basins',LEGACY/'cached_basins.py')
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
    partition.WaterPartition=CachedPartition
    terrain_basins.fill_spill=mod.fill_spill
    model,state=read_checkpoint(parent/latest)
    assert model.time_years==108000 and state['completed_updates']==24
    z=model.surface_m.copy()
    rec=model.hydraulic_receiver.ravel().copy()
    heads=read(L/'shadow_replay/C-006/CONTROLS.json')['heads']
    principals=[int((y+3200)//50*z.shape[1]+(32900+3200)//50) for y in (18100,23700)]
    witness={h:trace(rec,model.outlets,h) for h in heads+principals}
    # A repeat unsupplied fill/spill pass on the unedited C-005 parent changes
    # eight registered routes. At constant age keep its actual pond/spill state.
    # Protect every spill path through its terminal, including its dry outlet reach.
    raw_parent=mod._raw_basins(z,model.outlets)[0]
    special=(raw_parent!=rec)
    locked=special.copy()
    for donor in mod._downstream_order(rec):
        if locked[donor]:locked[rec[donor]]=True
    guard=model.fixed.copy()|model.outlets|np.isfinite(model.water_stage_m)|locked.reshape(z.shape)
    guard[515:561,384]=True
    for path in witness.values():guard.flat[path]=True
    guard=binary_dilation(guard,structure=np.ones((3,3),bool),iterations=2)
    with np.load(LEGACY/'candidate_r1/out/JUNCTION.npz') as j:
        wall=(j['cap']-j['source_bed']>8)&~model.fixed&~j['corridor']
    core=np.s_[64:-64,64:-64]
    interior=np.zeros_like(wall);interior[core]=True;wall &= interior
    editable=wall&~guard
    w=np.clip(distance_transform_edt(editable)/4,0,1)
    from world_model.canyon_gullies import contributing_cells, gully_redistribution
    order=mod._downstream_order(rec)
    area=contributing_cells(rec,order).reshape(z.shape)
    # Select multi-cell native flow lines by their actual downstream course.
    # Principal and finite-water paths stay held. A sidewall line ending at
    # a local basin is eligible, and its trunk connection is never inferred.
    eligible=(wall & (w>0) & (area>=16)).ravel()
    length=np.zeros(rec.size,dtype=np.int32)
    for n in order[::-1]:
        if eligible[n]:
            length[n]=1+(length[rec[n]] if rec[n]!=n else 0)
    connected=length>=4
    for n in order:
        if connected[n] and eligible[rec[n]]:
            connected[rec[n]]=True
    gully_mask=wall & ~np.isfinite(model.water_stage_m) & (area>=24) & (area<=2400)
    shift=gully_redistribution(area,connected.reshape(z.shape),wall,w)
    def measures(surface):
        return dict(gully_relief_mean_m=float((gaussian_filter(surface,4.)-surface)[gully_mask].mean()),
                    wall_curvature_m=float(np.mean(abs(laplace(gaussian_filter(surface,1.2)))[wall])),
                    fine_detail_p90_m=float(np.percentile(abs(surface-gaussian_filter(surface,.75))[wall],90)),
                    longest_gentle_m=350.)
    before=measures(z)
    for factor in [1.,.9,.8,.7,.6,.5,.4,.3,.2,.1]:
        after=measures(z+factor*shift)
        if after['fine_detail_p90_m']>=max(before['fine_detail_p90_m'],12.111461179288312)*.9:break
    assert after['fine_detail_p90_m'] >= max(before['fine_detail_p90_m'],12.111461179288312)*.9
    assert after['gully_relief_mean_m'] > before['gully_relief_mean_m']
    model.bedrock_m+=factor*shift
    np.testing.assert_array_equal(model.surface_m[guard],z[guard])
    # Recompute the exact frozen solver's dry routing rule. The only exceptions
    # are the existing finite-water spill edges, on verbatim original geometry.
    raw_new=mod._raw_basins(model.surface_m,model.outlets)[0]
    candidate_rec=raw_new.copy()
    candidate_rec[special]=rec[special]
    order=mod._downstream_order(candidate_rec)
    assert len(order)==rec.size and np.array_equal(candidate_rec[locked],rec[locked])
    original_head=np.fmax(z,model.water_stage_m).ravel()
    new_head=np.fmax(model.surface_m,model.water_stage_m).ravel()
    before_rise=np.maximum(0.,original_head[rec]-original_head)
    after_rise=np.maximum(0.,new_head[candidate_rec]-new_head)
    assert np.max(after_rise-before_rise)<=1e-8
    # Model was loaded with empty transient water graph. All serialized stage
    # geometry is protected; bind the independently recomputed receiver field.
    assert model._interval_graph is None and model._water is None
    model.hydraulic_receiver=candidate_rec
    model._water_surface_m=model.surface_m.copy()
    model.check()
    new=model.surface_m
    paths_after={h:trace(model.hydraulic_receiver.ravel(),model.outlets,h) for h in witness}
    changed=[h for h in witness if not np.array_equal(witness[h],paths_after[h])]
    assert not changed, changed
    routes=hydraulic_witnesses(model)
    bench=lambda v:max([0]+[len(seg)*50 for seg in ''.join('1' if abs(d)<=10 else ' ' for d in np.diff(v[515:561,384])).split()])
    assert bench(z)==bench(new)==350 and all(r['reaches_west_receiver'] for r in routes)
    after=measures(new)
    write(a.out/'BUILD.json',dict(factor=factor,changed_cells=int(np.count_nonzero(z!=new)),protected_cells=int(guard.sum()),
          before=before,after=after,changed_witness_paths=changed,routes=routes,solid_residual_m3=model.check(),
          eligible_line_cells=int(connected.sum()),longest_native_chain=int(length.max()),zero_time_refinement=True,age=model.time_years,source=identity, lake_routed_edges=int(special.sum()), protected_spill_path_cells=int(locked.sum()), recomputed_dry_receivers_changed=int(np.count_nonzero(candidate_rec!=rec)), all_receiver_edges_checked=int(len(order)), largest_increase_in_hydraulic_rise_m=float(np.max(after_rise-before_rise)), hydraulic_method="Dated finite lake stage, storage and complete spill paths preserved. Recomputed native steepest descent on the candidate dry surface. Compared every edge and verified acyclicity."))
    receipt=publish(model,a.out/latest,completed_updates=state['completed_updates'],rng_state=state['wall_rng_state'],inputs_identity=file_identity(HERE/'FIX.json'))
    steps[-1]['parent_evolution_checkpoint']=steps[-1]['checkpoint']
    steps[-1]['checkpoint']=receipt
    steps[-1]['post_update_refinement']='C-010 same-age drainage-area gully incision and sediment redistribution; dated finite-water state with a new dry-side native receiver solve.'
    write(a.out/'STEPS.json',steps)
    np.savez_compressed(a.out/'SURFACES.npz',baseline=z[core],candidate=new[core])
    write(a.out/'CLAIMS.json',dict(candidate='C-010',changed=plan['change'],expect_visible=[{'where':'Native canyon walls along both principal branches','what':plan['visible']}],
          expect_measured=[dict(measure=k,parent=v,candidate=after[k]) for k,v in before.items()],protected_kept=plan['protected'],
          not_claimed='Final canyon quality, new elapsed age, or renewed last-interval discharge.'))
    subprocess.run([read(LEGACY/'LAST-TWO.json')['gis_python'],'-B',str(HERE/'render.py'),str(a.out)],check=True)
if __name__=='__main__':dispatch(main)





