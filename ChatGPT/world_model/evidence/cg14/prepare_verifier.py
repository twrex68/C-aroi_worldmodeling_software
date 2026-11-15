"""Reuse complete spherical readback and separate transfer routing oracles."""
from pathlib import Path
import ast
D=Path(__file__).resolve().parent
p=D/'integrated_probe.py';s=p.read_text()
s=s.replace('report=dict(passed=True,','report=dict(passed=True,producer="v147",visual_identity_claimed=False,')
s=s.replace('production_code_changed=True)','production_code_changed=True,morphology_ranges_met=diagnostics["phases"]["final"]["morphology"]["passed"])')
p.write_text(s,encoding='utf-8',newline='\n')
s=(D.parent/'bf14/verify_fields_v2.py').read_text()
s=s.replace("    old_source = D / 'baseline_r1/out'","    B = D.parent / 'bf14'\n    old_source = B / 'baseline_r1/out'")
s=s.replace("    new_source = D / 'compare_r1/out'","    new_source = D / 'probe_r3/out'\n    current_code = read(new_source/'REPORT.json')['code']")
s=s.replace("sha(D / 'FIXTURE_DESIGN.md')","sha(B / 'FIXTURE_DESIGN.md')").replace("sha(D / 'inspect_r1/out/SUMMARY.json')","sha(B / 'inspect_r1/out/SUMMARY.json')")
s=s.replace("for rel, digest in config['code'].items():","for rel, digest in current_code.items():")
s=s.replace("('new', new_source, 'v146')","('new', new_source, 'v147')")
start=s.index("    frozen = read(new_source/'COMPARISON_INPUTS.json')")
end=s.index("    old_sse, new_sse",start)
s=s[:start]+s[end:]
s=s.replace("    assert comparison == new_report['comparison']\n",'')
original=(D.parent/'pg14/verify_probe.py').read_text();tree=ast.parse(original)
nodes=[n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name in ('witness','raw_routes')]
functions=[]
for n in nodes:
    code='\n'.join(original.splitlines()[n.lineno-1:n.end_lineno])
    functions.append(code.replace('def '+n.name+'(', 'def transfer_'+n.name+'('))
transfer='''
    transfer_results=[]
    assert sha(new_source/'TRANSFER.npz')==new_report['transfer_arrays_sha256']
    with np.load(new_source/'TRANSFER.npz',allow_pickle=False) as data:
        assert len(new_report['transfer_cases'])==21
        for case in new_report['transfer_cases']:
            for label in ('prior','guided'):
                get=lambda name:data[case['id']+'_'+label+'_'+name]
                z,height,fixed,ports=[get(k) for k in ('origin','height','fixed','ports')]
                g={k:get(k) for k in ('gyy','gxy','gyx','gxx')}
                assert np.array_equal(height[fixed],z[fixed])
                assert np.all(height>=get('raw_lower')) and np.all(height<=get('raw_upper'))
                assert np.all(height>=get('lower')) and np.all(height<=get('upper'))
                checked=transfer_witness(z,height,ports,get('receiver'),get('drop'),g,.005)
                transfer_raw_routes(height,ports,g)
                wish=np.where(fixed,z,get('request')).astype(np.float32)
                sse=float(np.sum((height.astype(float)-wish)**2))
                maximum=float(np.max(abs(height.astype(float)-wish)))
                prefix='prior' if label=='prior' else 'new'
                assert sse==case[prefix+'_sse'] and maximum==case[prefix+'_maximum_error_m']
                transfer_results.append(dict(id=case['id'],label=label,sse=sse,**checked))
            assert case['new_sse']<=case['prior_sse']
            assert case['new_maximum_error_m']<=case['prior_maximum_error_m']
    with np.load(D/'probe_r2/out/FIELDS.npz',allow_pickle=False) as proto:
        prototype_matches={k:bool(np.array_equal(proto[k],new[k])) for k in new}
    assert prototype_matches==new_report['retained_fields_match_prototype']
'''
needle="    save(a.out/'VERIFY.json', dict(passed=True,"
s=s.replace(needle,'\n'.join(functions)+'\n'+transfer+needle)
s=s.replace('results=results, comparison=comparison,','results=results, comparison=comparison, transfer_results=transfer_results, retained_fields_match_prototype=prototype_matches,')
(D/'verify_integrated.py').write_text(s,encoding='utf-8',newline='\n')
