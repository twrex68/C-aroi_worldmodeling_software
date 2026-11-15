"""Independently close the joint tree, certify its error lower bound, bind tests."""
import argparse,hashlib,json,subprocess,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    v=read(D/'verify_r1/out/VERIFY.json');assert v['passed']
    assert sha(D/'probe_r1/out/REPORT.json')==v['source_report_sha256'] and sha(D/'probe_r1/out/PAIRED.npz')==v['source_arrays_sha256']
    with np.load(D/'probe_r1/out/PAIRED.npz',allow_pickle=False) as f:z={k:f[k] for k in f.files}
    r=z['selected_receiver'].ravel();drops=z['selected_drop'].ravel();shape=z['base'].shape
    # Tree adjacency and queue orders are independent of producer height ordering.
    children=[[] for _ in range(r.size)];roots=[]
    for node,parent in enumerate(r):
        if parent>=0:children[parent].append(node)
        else:roots.append(node)
    order=list(roots)
    for parent in order:order.extend(children[parent])
    assert len(order)==r.size and len(set(order))==r.size
    lo=z['lower'].ravel().copy();hi=z['upper'].ravel().copy()
    for parent in reversed(order):
        for child in children[parent]:
            exact=float(hi[child])-drops[child];candidate=np.float32(exact)
            if float(candidate)>exact:candidate=np.nextafter(candidate,np.float32(-np.inf))
            while float(hi[child])-float(candidate)<drops[child]:candidate=np.nextafter(candidate,np.float32(-np.inf))
            hi[parent]=min(hi[parent],candidate)
    for parent in order:
        for child in children[parent]:
            exact=float(lo[parent])+drops[child];candidate=np.float32(exact)
            if float(candidate)<exact:candidate=np.nextafter(candidate,np.float32(np.inf))
            while float(candidate)-float(lo[parent])<drops[child]:candidate=np.nextafter(candidate,np.float32(np.inf))
            lo[child]=max(lo[child],candidate)
    assert np.array_equal(lo.reshape(shape),z['selected_lower']) and np.array_equal(hi.reshape(shape),z['selected_upper'])
    target=z['final_reference'].ravel();pointwise=np.clip(target,lo,hi);lb=float(np.sum((pointwise.astype(float)-target)**2))
    assert lb==v['final_sse_closed_box_lower_bound'] and lb>v['old_final_sse']
    np.savez_compressed(a.out/'LOWER_BOUND.npz',lower=lo.reshape(shape),upper=hi.reshape(shape),pointwise_best=pointwise.reshape(shape))
    tiny=read(D/'focused_r1/out/TESTS.json');assert tiny['passed'] and tiny['prototype_sha256']==sha(D/'joint.py')
    assert sha(D/'focused_r1/out/TINY.npz')==tiny['arrays_sha256'] and len(tiny['cases'])==24 and tiny['enumerated_fields']==3000
    with np.load(D/'focused_r1/out/TINY.npz',allow_pickle=False) as f:
        for case in tiny['cases']:
            get=lambda k:f[case['name']+'_'+k]
            assert np.array_equal(get('selected_initial').astype(float)-get('selected_final'),get('cut'))
            ports=get('ports');assert np.array_equal(get('selected_initial')[ports],get('base')[ports]) and np.array_equal(get('selected_final')[ports],get('base')[ports])
    source=D.parent/'cg14/TEST_INPUTS.json';identity=read(source)
    actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*identity['pathspecs']],cwd=a.root).decode('utf-8').strip('\0').split('\0')))
    assert actual==[v['path'] for v in identity['files']]
    for row in identity['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    attpath=a.root/'ChatGPT/world_model/attestations/20261114_cg14_local.json';att=read(attpath)
    assert att['passed'] and att['tests_run']==443 and not att['skips'] and att['full_suite_rerun']
    for row in att['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    save(a.out/'IDENTITY.json',dict(passed=True,tests_passed=443,skips=0,full_suite_rerun=False,input_files=len(actual),all_hashes_match=True,file_set_unchanged=True,
        source_identity=dict(path=source.relative_to(a.root).as_posix(),sha256=sha(source)),carried_attestation=dict(path=attpath.relative_to(a.root).as_posix(),sha256=sha(attpath)),
        verification_sha256=sha(D/'verify_r1/out/VERIFY.json'),focused_sha256=sha(D/'focused_r1/out/TESTS.json'),exact_tree_closure=True,
        final_sse_lower_bound=lb,old_final_sse=v['old_final_sse'],excess_over_old_final_sse=lb-v['old_final_sse'],lower_bound_sha256=sha(a.out/'LOWER_BOUND.npz'),
        lower_bound_scope='This fixed-incision joint forest and original stage intervals only; not all possible joint paths or variable incision.',
        scientific_acceptance=False,production_adoption=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
