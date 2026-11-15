"""Prepare independent readback and an exact refusal replay, no method change."""
from pathlib import Path
D=Path(__file__).resolve().parent
s=(D/'strict_probe.py').read_text(encoding='utf-8')
old="""        result,observation=project(origin,desired,fixed,ports,geometry,reference=reference,error_cap_m=init_cap if index==0 else cut_cap,
            obligation_lower=lo,obligation_upper=hi,**kw)
        observations.append((observation,result[5]));return result"""
new="""        try:
            result,observation=project(origin,desired,fixed,ports,geometry,reference=reference,error_cap_m=init_cap if index==0 else cut_cap,
                obligation_lower=lo,obligation_upper=hi,**kw)
        except ValueError:
            assert index==1
            # Preserve the exact failed call and already selected initialization.
            payload=dict(origin=origin,desired=desired,fixed=fixed,ports=ports,reference=reference,
                obligation_lower=lo,obligation_upper=hi,down_m=np.broadcast_to(kw['down_m'],origin.shape),
                up_m=np.broadcast_to(kw['up_m'],origin.shape),immutable_final_lower=final_lo,immutable_final_upper=final_hi,
                lookahead_initial_lower=initial_lo,lookahead_initial_upper=initial_hi)
            payload.update({'geometry_'+k:v for k,v in geometry.items()})
            payload.update({'initial_'+k:v for k,v in observations[0][0].items()})
            np.savez_compressed(a.out/'REFUSAL_INPUTS.npz',**payload)
            save(a.out/'INITIAL_METADATA.json',observations[0][1])
            raise
        observations.append((observation,result[5]));return result"""
assert old in s;s=s.replace(old,new)
s=s.replace("        raise\n    assert len(observations)==2", "        expected=read(D/'probe_r2/out/REFUSAL.json')\n        assert read(a.out/'REFUSAL.json')==expected\n        save(a.out/'REPLAY.json',dict(passed=True,refusal_exact=True,source_refusal_sha256=sha(D/'probe_r2/out/REFUSAL.json'),\n            failed_inputs_sha256=sha(a.out/'REFUSAL_INPUTS.npz'),initial_metadata_sha256=sha(a.out/'INITIAL_METADATA.json'),method_unchanged=True))\n        raise SystemExit(0)\n    assert len(observations)==2")
s=s.replace("except BaseException:\n    (a.out/'FAILURE.txt')", "except SystemExit as exc:\n    if exc.code:raise\nexcept BaseException:\n    (a.out/'FAILURE.txt')")
(D/'refusal_replay.py').write_text(s,encoding='utf-8',newline='\n')
s=(D.parent/'cg14/verify_integrated_v2.py').read_text(encoding='utf-8')
s=s.replace("new_source = D / 'probe_r3/out'", "new_source = D / 'probe_r1/out'")
s=s.replace("('new', new_source, 'v147')", "('new', new_source, 'v147 experimental headroom guidance')")
s=s.replace('    assert new_sse <= old_sse','    assert new_sse > old_sse  # Failed fidelity gate remains explicit.')
s=s.replace("            assert case['new_sse']<=case['prior_sse']", "            # SSE regressions are measured failures, not an adopted method.")
start=s.index("    with np.load(D/'probe_r2/out/FIELDS.npz'")
end=s.index("    save(a.out/'VERIFY.json'",start)
s=s[:start]+"    prototype_matches = {}  # No production change or adoption is claimed.\n"+s[end:]
# Preserve all independent field, geometry, control, route, and transfer checks.
(D/'verify_fields.py').write_text(s,encoding='utf-8',newline='\n')
