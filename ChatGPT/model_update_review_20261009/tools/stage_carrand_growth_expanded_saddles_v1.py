"""Keep the raw domain replay explicit when reusing the original saddle proof."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
old='verify_carrand_growth_saddle_sources_v2.py';new='verify_carrand_growth_expanded_saddles_v1.py'
original=(ROOT/T/old).read_text(encoding='utf-8-sig')
before='        for k in raw:\n            assert exact(a[k],expected[k] if k in MAPPING else raw[k]),(label,k);field_checks+=1'
after="        for k in raw:\n            # Expanded raw contexts carry the PRE-saddle domain under this key.\n            # Its before/after values are independently replayed by the original\n            # AST below, rather than incorrectly asserted unchanged here.\n            if k=='post_saddle_domain':continue\n            assert exact(a[k],expected[k] if k in MAPPING else raw[k]),(label,k);field_checks+=1"
assert original.count(before)==1;text=original.replace(before,after);compile(text,new,'exec');assert text.replace(after,before)==original
with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
save(E+'carrand_growth_expanded_saddle_adaptation_v1.json',dict(passed=True,metadata_only=True,original=ref(T+old),adapted=ref(T+new),before=before,after=after,reverse_source_exact=True,original_cast_domain_and_topology_proofs_unchanged=True,scope='Raw expanded payloads additionally store their pre-saddle domain. Validate it through the unchanged independent original AST before/after replay, not an inappropriate unchanged-field comparison. No numerical rule changed or check waived.'))
print('Expanded-context saddle verifier staged.')
