"""Same saved-prefix readback as 27 October, bound to the bed-rise diagnostic.
REUSE CHECK: stage_d_prefix_readback_20261027 already owns checkpoint/domain
readback. This scratch adaptation changes source/generation bindings only;
scientific red gates are reported separately from structural completion.
"""
import hashlib,json,os,sys,time,traceback
from pathlib import Path
import numpy as np
import l3_mountain_lem_v62 as D
root=Path(__file__).resolve().parents[4]; rf=root/'v3_new_world/modeling/intermediates/rf1'; ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=rf/'mountain_lem_20261029_lp_bed_prefix5_v62'; work=rf/'_work_mountain_lem_20261029_lp_bed_prefix5_v62'
plan_file=rf/'_work_mountain_lem_20261029_lp_bed_plan_v62/lp_tile_plan.json'; receipt=ev/'bed_prefix5_readback_20261029.json'; started=time.perf_counter()
assert not receipt.exists()
def failed(kind,value,tb):
    with receipt.with_suffix('.failure.json').open('x',encoding='utf-8') as f:
        json.dump(dict(passed=False,error=''.join(traceback.format_exception(kind,value,tb))),f,indent=2); f.flush();os.fsync(f.fileno())
sys.excepthook=failed
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
owner=json.loads((ev/'bed_prefix5_v62_20261029_owner.result.json').read_text()); start=json.loads((ev/'bed_prefix5_v62_20261029_owner.start.json').read_text())
report=json.loads((out/'report.json').read_text()); provenance=json.loads((out/'PROVENANCE.json').read_text()); plan=json.loads(plan_file.read_text())
assert owner['state']=='WORKER_EXITED' and owner['exit_code']==0 and owner['accounting']['active_processes']==0
assert start['limits']['memory_bytes']==34359738368 and start['limits']['wall_seconds']==1800 and start['limits']['cpu_count']==4
assert owner['logical_output_bytes']<start['limits']['output_bytes'] and owner['accounting']['reported_peak_job_memory_bytes']<=start['limits']['memory_bytes']
assert report['producer']=='l3_mountain_lem_v62.py' and report['slug']=='lp' and report['window']==[0,0,7572,8192]
assert report['diagnostic_prefix_v53']==dict(incomplete=True,executed_steps=5,planned_max_steps=600,acceptance='not_assessed')
assert all(report['gates'][g] is True for g in ('source_minimum_respected','protection_bit_exact','held_bit_exact','ceiling_zero_exceedance'))
assert not (out/'ACCEPTANCE.json').exists() and report['all_green'] is False
assert report['tiles']==len(report['tile_ledger'])==len(plan['tiles'])==153
assert sha(plan_file)=='484c600acdd405b29f4b1ec998276bb99109c2a24863abefe3a6998afc6cf651'
field=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz'
assert sha(field)=='0de6ac955544b6fc5702b98d54f0a47f23febbca79b91fac584a1a21c863016f'
assert report['lone_cone_local_ceiling_v55']['ceiling_excess_cells']==0
assert '--lone-core-target' not in start['command'] and '--pass-counter-ramp' in start['command']
assert report['pass_counter_ramp_v62']['enabled'] is True
outputs={}
for row in provenance['outputs']:
    path=root/row['path']; assert path.stat().st_size==row['bytes']; outputs[path.name]=sha(path); assert outputs[path.name]==row['sha256']
names=('lp_lem.npy','lp_lem_domain.npy','lp_lem_start.npy','lp_lem_raw.npy'); z,domain,zstart,raw=(np.load(out/n,mmap_mode='r') for n in names)
assert all(a.shape==(7572,8192) for a in (z,domain,zstart,raw)) and domain.dtype==np.bool_
assert all(np.isfinite(a).all() for a in (z,zstart,raw))
assert int(domain.sum())==report['domain_px']==sum(t['own_px'] for t in plan['tiles'])==11005281
assert np.array_equal(raw[~domain],zstart[~domain])
lab,tile_of_group,tiles=D.make_tiles(domain,*domain.shape); assert len(tiles)==153; checks=[]
for i,(tile,row,planned) in enumerate(zip(tiles,report['tile_ledger'],plan['tiles'])):
    bbox=[int(v) for v in tile['bbox']]; assert row['tile']==planned['tile']==i and row['bbox']==planned['bbox']==bbox
    assert row['steps']==5 and row['diagnostic_prefix_v53']['incomplete'] is True and row['diagnostic_prefix_v53']['planned'] in (300,600)
    checkpoint=work/f'tile_{i:04d}.npz'
    with np.load(checkpoint,allow_pickle=False) as saved:
        assert set(saved.files)=={'z','bbox','meta'} and saved['bbox'].tolist()==bbox
        meta=json.loads(str(saved['meta'])); assert meta['sig']==row['sig'] and meta['steps']==5 and meta['diagnostic_prefix_v53']==row['diagnostic_prefix_v53']
        y0,y1,x0,x1=bbox; own=(tile_of_group[lab[y0:y1,x0:x1]]==i)&(lab[y0:y1,x0:x1]>0)
        assert int(own.sum())==row['own_px']==planned['own_px']
        assert np.array_equal(saved['z'][own],raw[y0:y1,x0:x1][own])
    checks.append(dict(tile=i,owned=row['own_px'],seconds=row['seconds'],checkpoint_sha256=sha(checkpoint)))
assert len(list(work.glob('tile_*.npz')))==153
result=dict(schema='stage-d-prefix-independent-readback-v1',status='diagnostic_only',passed=True,seconds=time.perf_counter()-started,
    owner_seconds=owner['elapsed_seconds'],peak_job_memory_bytes=owner['accounting']['reported_peak_job_memory_bytes'],active_output_bytes=owner['logical_output_bytes'],
    source_field_sha256=sha(field),report_sha256=sha(out/'report.json'),plan_sha256=sha(plan_file),output_sha256=outputs,domain_px=int(domain.sum()),tiles=len(checks),tile_checks=checks,
    ceiling_excess_cells=0,raw_held_equal=True,raw_owned_checkpoint_equal=True,producer_gates=report['gates'],pass_summary=report['pass_saddles_v19']['summary'],incomplete=True,terrain_accepted=False,gis_ready=False)
with receipt.open('x',encoding='utf-8') as f:
    json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
