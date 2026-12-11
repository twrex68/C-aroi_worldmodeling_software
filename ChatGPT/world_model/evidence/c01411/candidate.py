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
    parent=HERE.parent/'c01111/candidate_r1/out'
    latest='LATEST-COMPLETE-50m.npz'
    plan=read(HERE/'PLAN.json')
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
    for donor in mod._downstream_order(rec)[::-1]:
        if locked[donor]:locked[rec[donor]]=True
    guard=model.fixed.copy()|model.outlets|np.isfinite(model.water_stage_m)|locked.reshape(z.shape)
    guard[515:561,384]=True
    for path in witness.values():guard.flat[path]=True
    guard=binary_dilation(guard,structure=np.ones((3,3),bool),iterations=2)
    with np.load(LEGACY/'candidate_r1/out/JUNCTION.npz') as j:
        wall=(j['cap']-j['source_bed']>8)&~model.fixed&~j['corridor']
    core=np.s_[64:-64,64:-64]
    interior=np.zeros_like(wall);interior[core]=True;wall &= interior
    from world_model.canyon_gullies import contributing_cells
    from world_model.canyon_wall_rounding import round_walls, first_trunk_labels
    parent_order=mod._downstream_order(rec)
    area=contributing_cells(rec,parent_order)
    samples=(wall & ~np.isfinite(model.water_stage_m)).ravel() & (area>=24) & (area<=2400)
    trunk=np.zeros(rec.size,dtype=np.uint8)
    for index,h in enumerate(principals):
        trunk[witness[h]] |= 1 << index
    from world_model.canyon_geologic_shelves import project_adjustment
    with np.load(HERE.parent/'c00509/candidate_r1/out'/latest,allow_pickle=False) as origin:
        origin_z=origin['bedrock_m']+origin['cover_m']
        origin_rec=origin['hydraulic_receiver'].ravel()
        origin_lock=mod._raw_basins(origin_z,origin['outlets'])[0]!=origin_rec
        for donor in mod._downstream_order(origin_rec)[::-1]:
            if origin_lock[donor]:
                origin_lock[origin_rec[donor]]=True
        np.testing.assert_array_equal(origin_z.ravel()[origin_lock],z.ravel()[origin_lock])
        np.testing.assert_array_equal(origin_rec[origin_lock],rec[origin_lock])
    guard |= binary_dilation(origin_lock.reshape(z.shape),structure=np.ones((3,3),bool),iterations=2)
    with np.load(HERE.parent/'c01111/verify_r1/out/GULLY-MEMBERSHIP.npz',allow_pickle=False) as cohort:
        samples[cohort['sample_flat']]=True
        original_labels=first_trunk_labels(rec,parent_order,trunk)[cohort['sample_flat']]
        np.testing.assert_array_equal(original_labels,cohort['parent_river'])
    from world_model.canyon_crossings import locate_crossings, tapered_crossing_shift, grade_jump
    first_river=first_trunk_labels(rec,parent_order,trunk)
    triples=locate_crossings(z,rec,area,wall,np.isfinite(model.water_stage_m),model.material_coordinate_m,model.cap_contact_m,model.layer_spacing_m,model.cap_thickness_m,first_river,trunk)
    adjustment,distance=tapered_crossing_shift(z,triples)
    from world_model.canyon_crossing_constraints import constrained_taper
    shift,guard,convergence,labels,crossing_audit=constrained_taper(model,z,wall,wall & (distance<10),guard,rec,parent_order,special,trunk,samples,adjustment,triples,mod._raw_basins,mod._downstream_order)
    broad_delta=float(np.percentile(abs(gaussian_filter(shift,20)[core]),99))
    assert broad_delta<=3.0 and np.all(shift[distance>=10]==0)
    def measures(surface):
        return dict(routed_crossing_grade_jump_mean=float(np.mean(abs(grade_jump(surface,triples)))),
                    max_frozen_crossing_worsening=float(np.max(abs(grade_jump(surface,triples))-abs(grade_jump(z,triples)),initial=0)),
                    crossing_grade_jump_mean=float(np.mean(abs(grade_jump(surface,triples)))),
                    wall_curvature_m=float(np.mean(abs(laplace(gaussian_filter(surface,1.2)))[wall])),
                    fine_detail_p90_m=float(np.percentile(abs(surface-gaussian_filter(surface,.75))[wall],90)),
                    longest_gentle_m=350.)
    before=measures(z)
    factor=1.
    after=measures(z+shift)
    assert after['fine_detail_p90_m']>=max(before['fine_detail_p90_m'],12.111461179288312)*.9
    assert after['crossing_grade_jump_mean']<before['crossing_grade_jump_mean'], (before,after)
    model.bedrock_m+=factor*shift
    np.testing.assert_array_equal(model.surface_m[guard],z[guard])
    # Recompute the exact frozen solver's dry routing rule. The only exceptions
    # are the existing finite-water spill edges, on verbatim original geometry.
    raw_new=mod._raw_basins(model.surface_m,model.outlets)[0]
    candidate_rec=raw_new.copy()
    candidate_rec[special]=rec[special]
    np.testing.assert_array_equal(candidate_rec[triples[0]],triples[1])
    np.testing.assert_array_equal(candidate_rec[triples[1]],triples[2])
    order=mod._downstream_order(candidate_rec)
    assert len(order)==rec.size and np.array_equal(candidate_rec[locked],rec[locked])
    np.testing.assert_array_equal(first_trunk_labels(candidate_rec,order,trunk)[samples],labels[samples])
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
          crossing_audit=crossing_audit,crossing_triples=int(len(triples[0])),distinct_crossings=int(np.unique(triples[1]).size),broad_shape_p99_m=broad_delta,original_spill_cells=int(origin_lock.sum()),sampled_parent_trunk_labels=np.bincount(labels[samples],minlength=4).tolist(),wall_projection=convergence,zero_time_refinement=True,age=model.time_years,source=identity, lake_routed_edges=int(special.sum()), protected_spill_path_cells=int(locked.sum()), recomputed_dry_receivers_changed=int(np.count_nonzero(candidate_rec!=rec)), all_receiver_edges_checked=int(len(order)), largest_increase_in_hydraulic_rise_m=float(np.max(after_rise-before_rise)), hydraulic_method="Dated finite lake stage, storage and complete spill paths preserved. Recomputed native steepest descent on the candidate dry surface. Compared every edge and verified acyclicity."))
    receipt=publish(model,a.out/latest,completed_updates=state['completed_updates'],rng_state=state['wall_rng_state'],inputs_identity=file_identity(HERE/'PLAN.json'))
    steps[-1]['parent_evolution_checkpoint']=steps[-1]['checkpoint']
    steps[-1]['checkpoint']=receipt
    steps[-1]['post_update_refinement']='C-014 same-age mass-balanced localized tributary ledge transition; dated finite-water state with a new dry-side native receiver solve.'
    write(a.out/'STEPS.json',steps)
    np.savez_compressed(a.out/'SURFACES.npz',baseline=z[core],candidate=new[core])
    write(a.out/'CLAIMS.json',dict(candidate='C-014',changed=plan['change'],expect_visible=[{'where':'Native canyon walls along both principal branches','what':plan['visible']}],
          expect_measured=[dict(measure=k,parent=v,candidate=after[k]) for k,v in before.items()],protected_kept=plan['protected'],
          not_claimed='Final canyon quality, new elapsed age, or renewed last-interval discharge.'))
    subprocess.run([read(LEGACY/'LAST-TWO.json')['gis_python'],'-B',str(HERE/'render.py'),str(a.out)],check=True)
if __name__=='__main__':dispatch(main)






