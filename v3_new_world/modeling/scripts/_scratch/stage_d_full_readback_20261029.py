"""Next saved-file readback of the approved full Stage D review candidate.
REUSE CHECK: stage_d_full_readback_20261028 owns full tile/array validation;
stage_d_prefix_readback_20261029 binds the verified bed source/plan. Extend
those checks for the current owners and separate R151 author disposition.
No terrain mutation, gate rewriting, or inference from truncated finding lists.
"""
import hashlib,json,os,sys,time,traceback
from pathlib import Path
import numpy as np
import importlib
carve='--carve-review' in sys.argv
D=importlib.import_module('l3_mountain_lem_v63' if carve else 'l3_mountain_lem_v62')
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=rf/'mountain_lem_20261029_bed_review_v62_lp';work=rf/('_work_'+out.name)
field=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz';plan_file=rf/'_work_mountain_lem_20261029_lp_bed_plan_v62/lp_tile_plan.json'
receipt=ev/'lp_bed_review_v62_full_readback.json'
if carve:
    out=rf/'mountain_lem_20261030_lone225_carve_v63_lp';work=rf/('_work_'+out.name)
    plan_file=rf/'_work_lone225_v63_plan_20261030/lp_tile_plan.json';receipt=ev/'lone225_v63_full_readback_20261030.json'
assert not receipt.exists();began=time.perf_counter()
def failed(kind,value,tb):
    with receipt.with_suffix('.failure.json').open('x',encoding='utf-8',newline='\n') as f:
        json.dump(dict(passed=False,error=''.join(traceback.format_exception(kind,value,tb))),f,indent=2);f.flush();os.fsync(f.fileno())
sys.excepthook=failed
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
owner_paths=sorted(ev.glob('lone225_carve_v63_owner_????.result.json' if carve else 'lp_bed_review_v62_owner_????.result.json'));assert 1<=len(owner_paths)<=2
owners=[read(p) for p in owner_paths];owner=owners[-1];start=read(Path(owner['start_record']))
assert owner['state']=='WORKER_EXITED' and owner['exit_code']==0 and all(o['accounting']['active_processes']==0 for o in owners)
assert all(isinstance(o['elapsed_seconds'],(int,float)) and o['elapsed_seconds']>0 for o in owners)
aggregate=sum(o['elapsed_seconds'] for o in owners);assert aggregate<=(5400 if carve else 63000)
assert start['limits']['memory_bytes']==34359738368 and start['limits']['cpu_count']==4
assert all(o['accounting']['reported_peak_job_memory_bytes']<=34359738368 for o in owners)
assert owner['logical_output_bytes']<(8589934592 if carve else 25769803776) and '--pass-counter-ramp' in start['command'] and '--lone-core-target' not in start['command']
report=read(out/'report.json');provenance=read(out/'PROVENANCE.json');complete=read(out/'COMPLETE.json');plan=read(plan_file)
assert report['producer']==('l3_mountain_lem_v63.py' if carve else 'l3_mountain_lem_v62.py') and report['slug']=='lp' and report['window']==[0,0,7572,8192]
assert complete['acceptance_state']=='REVIEW_PENDING' and not (out/'ACCEPTANCE.json').exists()
assert all(report['gates'][k] is True for k in ('source_minimum_respected','protection_bit_exact','held_bit_exact','ceiling_zero_exceedance'))
assert report['tiles']==len(report['tile_ledger'])==len(plan['tiles'])==153 and report['lone_cone_local_ceiling_v55']['ceiling_excess_cells']==0
assert sha(field)=='0de6ac955544b6fc5702b98d54f0a47f23febbca79b91fac584a1a21c863016f'
assert sha(plan_file)==(read(ev/'lone225_v63_plan_qualification_20261030.json')['plan_sha256'] if carve else '484c600acdd405b29f4b1ec998276bb99109c2a24863abefe3a6998afc6cf651')
outputs={}
for row in provenance['outputs']:
    p=(root/row['path']).resolve();assert p.is_relative_to(out.resolve()) and p.stat().st_size==row['bytes']
    outputs[p.name]=sha(p);assert outputs[p.name]==row['sha256']
for name,h in complete['output_hashes'].items():assert sha(out/name)==h
z,dom,zs,raw=(np.load(out/n,mmap_mode='r',allow_pickle=False) for n in ('lp_lem.npy','lp_lem_domain.npy','lp_lem_start.npy','lp_lem_raw.npy'))
assert all(a.shape==(7572,8192) for a in (z,dom,zs,raw)) and dom.dtype==np.bool_
assert all(np.isfinite(a).all() for a in (z,zs,raw)) and float(z.max())<=8424.001
assert int(dom.sum())==report['domain_px']==sum(t['own_px'] for t in plan['tiles'])==11005281
assert np.array_equal(raw[~dom],zs[~dom]) and np.array_equal(z[~dom],zs[~dom])
with np.load(field,allow_pickle=False) as source:
    protected=source['protect'].copy();minimum=source['source_minimum_land_height_m']
    with np.load(out/'pass_frame_v19.npz',allow_pickle=False) as frame:
        assert set(frame.files)=={'released','crest'} and not (frame['released']&frame['crest']).any()
        protected[frame['released']]=False;protected[frame['crest']]=True
    assert np.array_equal(z[protected],zs[protected]);finite=np.isfinite(minimum);assert (z[finite]>=minimum[finite]).all()
    controls={}
    for name in ('source_selected_water','source_fixed_bank','source_valley_active','outlets'):
        m=source[name];controls[name]=dict(cells=int(m.sum()),changed_from_prepared=int(np.count_nonzero(z[m]!=zs[m])))
lab,tile_of_group,tiles=D.make_tiles(dom,*dom.shape);assert len(tiles)==153;checks=[]
allowed=np.zeros(dom.shape,bool) if carve else None
for i,(tile,row,planned) in enumerate(zip(tiles,report['tile_ledger'],plan['tiles'])):
    bbox=[int(v) for v in tile['bbox']];assert row['tile']==planned['tile']==i and row['bbox']==planned['bbox']==bbox
    assert 0<row['steps']<=600 and not row.get('diagnostic_prefix_v53');checkpoint=work/f'tile_{i:04d}.npz'
    with np.load(checkpoint,allow_pickle=False) as saved:
        assert set(saved.files)=={'z','bbox','meta'} and saved['bbox'].tolist()==bbox;meta=json.loads(str(saved['meta']))
        assert meta['sig']==row['sig'] and meta['steps']==row['steps'] and meta['tile']==i and not meta.get('diagnostic_prefix_v53')
        y0,y1,x0,x1=bbox;own=(tile_of_group[lab[y0:y1,x0:x1]]==i)&(lab[y0:y1,x0:x1]>0)
        assert int(own.sum())==row['own_px']==planned['own_px']==meta['own_px']
        assert np.array_equal(saved['z'][own],raw[y0:y1,x0:x1][own]) and np.isfinite(saved['z']).all()
        if carve and i in (24,107):allowed[y0:y1,x0:x1]|=own
    checks.append(dict(tile=i,owned=row['own_px'],steps=row['steps'],sha256=sha(checkpoint)))
assert len(list(work.glob('tile_*.npz')))==153
findings=report['lone_summit_list'];complete_list=len(findings)==report['lone_summit_violations'];accepted=[];unresolved=[]
for row in findings:
    height=float(z[row['y'],row['x']]);gap=abs(height-float(row.get('target_used_m',float('inf'))))
    ok=row['reason_v43']=='height_off_local_target_v56' and height>2000 and gap+0.051<100
    (accepted if ok else unresolved).append(dict(lone=row['lone'],height_m=height,target_error_bound_m=gap+0.051,reason=row['reason_v43']))
passes=report['pass_saddles_v19'];routes_ok=passes['summary']['shaped']==passes['summary']['proven']==13 and report['gates']['pass_route_proof'] is True
result=dict(schema='stage-d-full-bed-independent-readback-v1',passed=True,status='STRUCTURALLY_VERIFIED_REVIEW_PENDING',seconds=time.perf_counter()-began,
    aggregate_owner_seconds=aggregate,active_output_bytes=owner['logical_output_bytes'],source_sha256=sha(field),report_sha256=sha(out/'report.json'),output_sha256=outputs,
    tiles=153,tile_checks=checks,effective_protection_equal=True,raw_owned_checkpoint_equal=True,control_checks=controls,producer_gates=report['gates'],
    all_shaped_passes_proven=routes_ok,pass_summary=passes['summary'],summit_findings_complete=complete_list,accepted_height_deviations=accepted,unresolved_height_findings=unresolved,
    author_numeric_and_pass_disposition_green=bool(routes_ok and complete_list and not unresolved),terrain_accepted=False,gis_ready=False,
    limitation='Structural proof and author numeric disposition are separate from morphology/hydrology/visual acceptance; truncated summit lists never imply all findings accepted.')
if carve:
    old=rf/'mountain_lem_20261029_bed_review_v62_lp';oldz=np.load(old/'lp_lem.npy',mmap_mode='r');oldraw=np.load(old/'lp_lem_raw.npy',mmap_mode='r')
    binding=read(root/'ChatGPT/world_model/profiles/lp_lone225_carve_review_20261030.json')
    assert report['tile_plan_v35']['rerolled']==[24,107] and report['tile_plan_v35']['resumed_inputs_same']==151
    recipe=report['lone_carve_v63']['rows'];assert len(recipe)==1 and recipe[0]['lone']==225 and recipe[0]['complete_cells']==recipe[0]['eligible_cells']==4905
    assert recipe[0]['effective']['accf']==[7.,7.] and recipe[0]['effective']['dmf']==[.5625,.5625]
    assert np.allclose(recipe[0]['effective']['km'],np.float32(1.25)*np.float32(25/60),rtol=0,atol=0)
    for row in checks:
        if row['tile'] not in (24,107):assert row['sha256']==binding['checkpoints'][f"tile_{row['tile']:04d}.npz"]
    assert np.array_equal(raw[~allowed],oldraw[~allowed])
    assert np.array_equal(zs,np.load(old/'lp_lem_start.npy',mmap_mode='r'))
    with np.load(field) as f:
        cls=f['source_cls'];labels,_=D.ndimage.label(cls==5,np.ones((3,3),bool));subject=labels==225;changed=z!=oldz
        assert int(subject.sum())==4905
        control_diff={k:int(np.count_nonzero(z[f[k]]!=oldz[f[k]])) for k in ('source_selected_water','source_fixed_bank','source_valley_active')}
        assert control_diff['source_selected_water']==control_diff['source_fixed_bank']==0
        result['carving_comparison']=dict(changed_cells=int(changed.sum()),changed_subject=int((changed&subject).sum()),
            changed_outside_subject=int((changed&~subject).sum()),changed_outside_grown_tiles=int((changed&~allowed).sum()),
            max_abs_m=float(np.max(np.abs(z-oldz))),controls=control_diff,prepared_start_bit_exact=True,unchanged_checkpoints_bit_exact=151,
            source_peak_final_before_after=[float(oldz[subject].max()),float(z[subject].max())],carving=report['lone_carve_v63'],
            changed_by_class={str(int(k)):int((changed&(cls==k)).sum()) for k in np.unique(cls[changed])})
    result['seconds']=time.perf_counter()-began
with receipt.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
