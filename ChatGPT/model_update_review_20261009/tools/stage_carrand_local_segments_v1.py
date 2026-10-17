"""Extend exact one-step journals in bounded25-step jobs, without resigning state."""
import datetime
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,CHAIN
s=(ROOT/T/'grow_carrand_fit_region_segment_v3.py').read_text(encoding='utf-8')
changes=[
 ('from carrand_native_return_v1 import original_return','from carrand_local_native_return_v1 import local_return'),
 ("goal==parent['completed_steps']+1", "1<=goal-parent['completed_steps']<=25"),
 ("        ok=state.dtype==np.float64 and hashlib.sha256(memoryview(state).cast('B')).hexdigest()==previous_hash", "        ok=state.dtype==np.float64 and (bool(resumed) or hashlib.sha256(memoryview(state).cast('B')).hexdigest()==previous_hash)"),
 ("commits=store.recover();assert len(commits)==2", "commits=store.recover();assert len(commits)==1+goal-parent['completed_steps']"),
 ("commit_path=store.root/'commit-000002.json'", "commit_path=store.root/('commit-%06d.json'%len(commits))"),
 ("one_actual_resumed_step=resumed==[True]", "all_actual_resumed_steps=resumed==[True]*(goal-parent['completed_steps'])"),
 ("np.array_equal(hist[:-1],previous_hist)","np.array_equal(hist[:len(previous_hist)],previous_hist)"),
 ("records[:-1]==previous_records", "records[:len(previous_records)]==previous_records"),
 ("sediment_ledger_balanced=abs(records[-1]['balance_err'])<=.01", "sediment_ledger_balanced=all(abs(r['balance_err'])<=.01 for r in records)"),
 ("abs(records[-1]['diffusion_volume_residual_m_km2'])<=diffusion_tolerance", "all(abs(r['diffusion_volume_residual_m_km2'])<=diffusion_tolerance for r in records[len(previous_records):])"),
 ("namespace['delegate_calls']==[True]", "namespace['delegate_calls']==[True]*(goal-parent['completed_steps'])"),
 ("returned,operator=original_return(current,", "returned,operator=namespace['return_native'](current,"),
 ("CARRAND_FIT_REGION_GROWTH_SEGMENT_v3", "CARRAND_FIT_REGION_GROWTH_SEGMENT_v4"),
 ("One actual fine-grid erosion step recovered from the exact parent under its verified inherited schedule.", "Up to25 actual fine-grid erosion steps recovered from the exact parent under the unchanged one-step journal signature and inherited schedule.")]
for a,b in changes:assert a in s,a;s=s.replace(a,b)
needle="    checks['all_native_shore_floors_survive_return']=bool((back>=target).all())"
assert needle in s
s=s.replace(needle,needle+"\n    saved=[]\n    for index,c in enumerate(commits[1:],2):\n        p=store.root/c['blob']['path']\n        with np.load(p,allow_pickle=False) as f:intermediate=f['z64'];step=int(f['done'])\n        native,_=namespace['return_native'](intermediate,cfg['inputs']['driver'],tuple(namespace['control']['native_shape']))\n        checks['checkpoint_%03d_constraints'%step]=bool(np.isfinite(intermediate).all() and np.all(intermediate>=floor-1e-8) and np.array_equal(intermediate[~own],z[~own]) and (native[yy,xx]>=target).all())\n        saved.append(dict(step=step,checkpoint=ref(p),commit=ref(store.root/('commit-%06d.json'%index))))")
s=s.replace("preflight=ref(preflight),parent_link=ref(link)","checkpoints=saved,preflight=ref(preflight),parent_link=ref(link)")
compile(s,'local_segments','exec')
with (ROOT/T/'grow_carrand_fit_region_segment_v4.py').open('xb') as f:f.write(s.encode('utf-8'))
state=current();save(CHAIN+'HOLD_local_schedules_v1.json',dict(controller_pid=state['pid'],creation_filetime=state['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Continue localized full-grid erosion and compare actual uninterrupted schedule; serial bounded jobs after current erosion.'))
print(state)
