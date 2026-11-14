"""Read retained array headers and code allocations, never construct terrain.

REUSE CHECK: use the rr14 journal, prior full-run plan and existing input
identities. Header arithmetic extends their allocation inventory; it is not
a new generator, benchmark harness or measured full-size memory claim.
"""
import argparse,hashlib,json,math,zipfile
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
import numpy as np
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
folder=a.root/'ChatGPT/world_model/evidence/rr14/candidate_r1/out'
entry=read(folder/'journal/commit-000001.json');blob=folder/'journal'/entry['blob']['path'];assert sha(blob)==entry['blob']['sha256']
fields=[]
with zipfile.ZipFile(blob) as archive:
    for member in archive.infolist():
        with archive.open(member) as stream:
            version=np.lib.format.read_magic(stream)
            assert version==(1,0),version
            shape,fortran,dtype=np.lib.format.read_array_header_1_0(stream)
            header_bytes=stream.tell()
        assert shape==(256,256) and not dtype.hasobject and not fortran
        payload=math.prod(shape)*dtype.itemsize
        assert header_bytes+payload==member.file_size
        fields.append(dict(name=member.filename,dtype=dtype.str,shape=list(shape),itemsize=dtype.itemsize,payload_bytes=payload,header_bytes=header_bytes))
n=4179*2839;percell=sum(f['itemsize'] for f in fields);payload=n*percell
code=a.root/'ChatGPT/world_model/drainage_contracts.py';source=code.read_text(encoding='utf-8')
for expected in ('hz = np.empty(9*n, np.float64)','hi = np.empty(9*n, np.int32)','for _ in range(32):'):
    assert expected in source
report=read(folder/'REPORT.json')
iterations={key:report['generation'][key]['error_search_iterations'] for key in ('initial_witness','witness')}
result=dict(passed=True,scope='Static allocation/header assessment, not full-size execution',candidate_blob_sha256=sha(blob),
    code=dict(path=code.relative_to(a.root).as_posix(),sha256=sha(code)),fields=fields,field_count=len(fields),
    payload_bytes_per_cell=percell,main_shape=[4179,2839],main_cells=n,projected_raw_payload_bytes=payload,
    old_blob_cap_bytes=1073741824,old_blob_cap_shortfall_bytes=max(0,payload-1073741824),
    schema_storage_note='Raw field storage only; NPZ headers, publication accounting, cache, verification and retained evidence are additional. No compression assumed.',
    heap=dict(slots=9*n,bytes=108*n),flood_named_allocation_bytes=133*n,flood_including_return_order_copy_bytes=141*n,
    allocation_scope='Only arrays allocated by one interval flood: levels4N, receiver4N, drops8N, order8N, settled1N and heap108N; return adds8N. Excludes caller fields, expression temporaries and native/runtime workspace. Not RSS or a complete peak.',
    recorded_error_search_iterations=iterations,max_flood_calls_per_stage=35,max_flood_calls_two_stages=70,
    call_count_note='Full-interval certificate, zero-error trial, initial feasible bracket and up to32 bisections per stage; empty intervals can skip a flood.',
    current_component_owner=read(a.root/'ChatGPT/world_model/evidence/rr14/candidate_r1_owner.result.json'),
    full_run_runtime_estimate=None,reason_no_runtime_estimate='One small candidate plus historical different algorithm cannot establish a full-size duration; use representative bounded scale measurements first.',
    global_memory_ceiling_bytes=34359738368,prior_full_run_job_ceiling_bytes=17179869184,
    component_job_ceiling_bytes=4294967296,global_cpu_count=4,
    limits_note='4 GiB was this component job allocation, not a new global ceiling. Do not ask to restore an already-authorized project memory limit.',
    pending_engineering=['Measure requested-path kernel scaling on analytic fixtures within current component support.',
        'Inventory overlapping caller arrays and complete producer phases against the existing full-run memory plan.',
        'Update scoped real-unit adapter/producer/descriptor and journal schema bindings only after scale proof; preserve historical defaults and full-size hold until validated.',
        'Run full local suite after production changes, using a measured cap at or below the author300-second maximum.',
        'Prepare a concrete next full-size candidate and review allowance request only after qualification and resource bounds are known.'],
    terrain_generated=False,arrays_materialized=False,new_terrain_attempts=0,new_layouts=0,full_size_authorized=False)
(a.out/'SCALE_ASSESSMENT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:result[k] for k in ('field_count','payload_bytes_per_cell','projected_raw_payload_bytes','old_blob_cap_shortfall_bytes','flood_named_allocation_bytes')}))
