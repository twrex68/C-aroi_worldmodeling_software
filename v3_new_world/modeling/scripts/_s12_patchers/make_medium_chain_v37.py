"""REUSE CHECK: v36 owns exact input closures, tracker and COMPLETE; extend that
installed chain with a frozen downstream-only review profile. Existing owner v3
bounds the entire sequential invocation. Default main and commands stay exact.
The source-aware consumers and saved-array checker are existing-line extensions.
No Stage C/D launch, automatic retry, scientific acceptance or alternate runner.
"""
import ast,hashlib,os
from pathlib import Path

ADDITION=r'''
def _downstream_signatures(name, slug, part, cmd):
    """Extend audited selectors; current native metadata is an additional input."""
    parent=cmd.copy()
    for flag in ('--native-source','--no-plate','--no-plates'):
        if flag in parent: parent.remove(flag)
    def path(flag): return (HERE / _one_flag(cmd,flag,True)).resolve()
    field,lem=path('--field'),path('--lem')
    if name=='stageF':
        parent[0]='l3_plains_stage_v11.py'
        inputs,_=_plains_signatures(slug,part,parent,[path('--glacial'),lem,field])
    elif name.startswith('interiors') or 'integrity' in name or name=='routingQA':
        kind='interiors' if name.startswith('interiors') else 'integrity' if 'integrity' in name else 'routingQA'
        parent[0]={'interiors':'l3_mountain_interiors_v11.py','integrity':'l3_drainage_integrity_v6.py','routingQA':'c1_terrain_routing_qa_v4.py'}[kind]
        if kind!='routingQA':
            i=parent.index('--lem');del parent[i:i+2]
        needs=[path('--heights').parent,field,lem]
        if '--basin-report' in cmd:needs.append(path('--basin-report'))
        inputs,_=_postplains_signatures(kind,slug,part,parent,needs)
    elif name in ('spike','collapse'):
        inputs=_base_input_signatures(cmd)
        inputs[PV.rel(path('--heights'))]=PV.sha256(path('--heights'))
        inputs[PV.rel(field/f'{slug}_uplift_field.npz')]=PV.sha256(field/f'{slug}_uplift_field.npz')
        pp=(HERE/RF/part/f'{slug}_partition.npz').resolve();inputs[PV.rel(pp)]=PV.sha256(pp)
        c=json.loads((HERE/'s13_postplains_input_contract_v1.json').read_text())
        geometry=(HERE/RF/(c['polar_fit'] if slug==c['polar_slug'] else c['native_transform'].format(slug=slug))).resolve()
        inputs[PV.rel(geometry)]=PV.sha256(geometry)
    else:raise ValueError('Unqualified downstream stage '+name)
    inputs.update(_base_input_signatures(cmd))
    for filename in ('pass_routes_v19.json','pass_frame_v19.npz'):
        p=lem/filename
        inputs['selection:'+PV.rel(p)]=_digest(p.is_file())
        if p.exists():inputs[PV.rel(p)]=PV.sha256(p)
    code=_code_signatures(HERE/cmd[0])
    checker=HERE/'_scratch/bed_full_contacts_20261030.py'
    for p in [checker,*PV.local_imports(checker)]:code[PV.rel(p)]=PV.sha256(p)
    return inputs,code


def _downstream_review():
    ap=argparse.ArgumentParser()
    ap.add_argument('--downstream-review',required=True)
    a=ap.parse_args();profile_path=Path(a.downstream_review).resolve()
    cfg=json.loads(profile_path.read_text(encoding='utf8'))
    assert cfg['approved'] is True and cfg['scope']=='downstream-review-only'
    slug,part=cfg['slug'],cfg['partition'];bundle=Path(cfg['output_root']).resolve()
    assert bundle.parent==(HERE/RF).resolve() and not bundle.exists()
    assert len(cfg['stages'])==10
    expected=['stageF','interiors_a','integrity_a','interiors_b','integrity_b','interiors_b2','spike','collapse','final_integrity','routingQA']
    assert [r['stage'] for r in cfg['stages']]==expected
    for group in ('frozen_inputs','frozen_code'):
        for rel,digest in cfg[group].items():assert PV.sha256(PV.PROJECT/rel)==digest,(group,rel)
    # Prior review completion can support the next authorized stage without being
    # mistaken for final visual acceptance. Rehash its complete input/code closure.
    for raw in cfg['verified_predecessors']:
        folder=Path(raw);rec=json.loads((folder/'COMPLETE.json').read_text())
        for group in ('input_hashes','code_hashes'):
            for rel,digest in rec[group].items():
                p=PV.PROJECT/rel
                if p.is_file():assert PV.sha256(p)==digest,rel
        ok,reasons=COMPLETE.stage_reusable(folder,rec['input_hashes'],rec['code_hashes'],require_accepted=False)
        assert ok,reasons
    bundle.mkdir()
    for row in cfg['stages']:
        name=row['stage'];cmd=row['command'];out=(HERE/_one_flag(cmd,'--out',True)).resolve()
        assert out.parent==bundle and not out.exists()
        assert '--native-source' in cmd and _one_flag(cmd,'--slug',True)==slug
        inputs,code=_downstream_signatures(name,slug,part,cmd)
        inputs[PV.rel(profile_path)]=PV.sha256(profile_path)
        # Verify every implicit static source still matches the frozen profile.
        for rel,digest in inputs.items():
            p=PV.PROJECT/rel
            if p.is_file() and not p.is_relative_to(bundle) and p!=profile_path:
                assert cfg['frozen_inputs'].get(rel)==digest,('unfrozen source',rel)
        for rel,digest in code.items():assert cfg['frozen_code'].get(rel)==digest,('unfrozen code',rel)
        full=[sys.executable,'-B','c1_tracked_run_v2.py','--retries','0','--authority',cfg['authority'],'--why',f'Approved native downstream review: {name}','--',*cmd]
        print(f'== START {name}',flush=True)
        r=subprocess.run(full,cwd=HERE)
        if r.returncode:raise SystemExit(f'STOPPED {name}: retained failed attempt')
        outputs,seeds=_outputs_from_provenance(out,cmd)
        again,again_code=_downstream_signatures(name,slug,part,cmd)
        again[PV.rel(profile_path)]=PV.sha256(profile_path)
        assert inputs==again and code==again_code,'Input/code changed during stage'
        contract=dict(producer_command=cmd,inputs=inputs,code=code,stage=name)
        receipt=out/'READBACK.json'
        check=[sys.executable,'-B','-m','_scratch.bed_full_contacts_20261030','--downstream-check',
            '--slug',slug,'--heights',row['height_output'],'--before',row['before'],
            '--field',_one_flag(cmd,'--field',True),'--lem',_one_flag(cmd,'--lem',True),
            '--receipt',str(receipt),'--contract-json',json.dumps(contract,separators=(',',':')),
            '--generation',str(out),'--subject-bbox',*map(str,cfg['subject_bbox']),
            '--subject-point',*map(str,cfg['subject_point'])]
        r=subprocess.run(check,cwd=HERE)
        if r.returncode:raise SystemExit(f'STOPPED {name}: independent check failed; retained')
        proof=json.loads(receipt.read_text());assert proof['passed'] is True
        outputs[receipt.name]=PV.sha256(receipt)
        COMPLETE.write_complete(out,generation_id=out.name,status='COMPLETE',input_hashes=inputs,code_hashes=code,
            parameters={'command':cmd},seeds=seeds,output_hashes=outputs,shapes={},completed_stages=[name],
            dependency_bundle={'scope':'Approved downstream review; independent source/effective-control/local-outlet check',
                               'readback_sha256':PV.sha256(receipt)},acceptance_state='REVIEW_PENDING',
            gates={'tracked_zero_exit':True,'provenance_outputs_exact':True,'independent_readback':True})
        ok,reasons=COMPLETE.validate_complete(out,inputs,code);assert ok,reasons
        print(f'== VERIFIED {name}; visual/final acceptance pending',flush=True)
    print('== Downstream review stages verified; final prescribed-network review and comparison still required',flush=True)

'''

def main():
    here=Path(__file__).resolve().parents[1];parent=here/'c1_s12_medium_chain_v36.py'
    assert hashlib.sha256(parent.read_bytes()).hexdigest()=='1cb51dba3f20967332982a3a8ae6dbd93f059cd00fc140552d9cff2f98fbee8f'
    source=parent.read_text(encoding='utf8');anchor='if __name__ == "__main__":\n    main()'
    assert source.count(anchor)==1
    replacement=ADDITION+'if __name__ == "__main__":\n    if "--downstream-review" in sys.argv: _downstream_review()\n    else: main()'
    body=source.replace(anchor,replacement);ast.parse(body)
    assert body.replace(replacement,anchor)==source
    out=here/'c1_s12_medium_chain_v37.py'
    with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
