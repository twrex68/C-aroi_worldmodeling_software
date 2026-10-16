"""Prove omitted-source dilation cannot join a retained candidate component."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
held('pass2122_v1')
old=T+'verify_carrand_growth_saddle_sources_v1.py';new=T+'verify_carrand_growth_saddle_sources_v2.py'
s=(ROOT/old).read_text(encoding='utf-8')
before="        assert not (selected&~raw['saved_own']&~expected['ps_rel']).any()"
after="""        # An omitted source cell can dilate four cells into this rectangle;
        # eight-neighbour labeling can bridge one more. Keep the complete
        # selected dilated support beyond that entire five-cell strip.
        cy,cx=np.where(connected);margins=[]
        if b[0]>0:margins.append(int(cy.min())+1)
        if b[1]<7572:margins.append(h-int(cy.max()))
        if b[2]>0:margins.append(int(cx.min())+1)
        if b[3]<8192:margins.append(w-int(cx.max()))
        omitted_clearance=min(margins) if margins else None
        assert omitted_clearance is None or omitted_clearance>5,(label,omitted_clearance)
        del cy,cx
        assert not (selected&~raw['saved_own']&~expected['ps_rel']).any()"""
assert s.count(before)==1;s=s.replace(before,after)
before="components=component_rows,held_pass_contacts=contacts))"
after="components=component_rows,held_pass_contacts=contacts,omitted_source_clearance_cells=omitted_clearance))"
assert s.count(before)==1;s=s.replace(before,after)
before="all_candidate_components_disjoint=True,all_existing_fitting_targets_disjoint=True"
after="all_candidate_components_disjoint=True,all_omitted_source_dilation_and_adjacency_excluded=True,all_existing_fitting_targets_disjoint=True"
assert s.count(before)==1;s=s.replace(before,after)
s=s.replace('CARRAND_GROWTH_COMPONENT_CANDIDATES_v1.npz','CARRAND_GROWTH_COMPONENT_CANDIDATES_v2.npz').replace('CARRAND_GROWTH_POSTSADDLE_SOURCES_VERIFIED_v1.json','CARRAND_GROWTH_POSTSADDLE_SOURCES_VERIFIED_v2.json')
compile(s,new,'exec')
with (ROOT/new).open('x',encoding='utf-8',newline='\n') as f:f.write(s)
fix=E+'carrand_growth_component_boundary_proof_v2.json'
save(fix,dict(passed=True,metadata_only=True,original=ref(old),successor=ref(new),issue='A non-touching rectangle edge alone does not exclude radius-four support from an omitted external source, plus one eight-neighbour labeling step.',strengthening='Require every selected dilated component to lie beyond the complete five-cell boundary strip, unless that side is the physical full-sheet edge. Retain the measured clearance per region. All original field, AST, global-index, ownership and exact-coverage checks still execute.',numerical_source_changed=False,previous_verification_retained=True))
cfg=read(P+'carrand_growth_postsaddle_sources_verified_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for path in (new,T+'strengthen_carrand_growth_component_guard_v2.py'):sources[path]=ref(path)
stem='carrand_growth_postsaddle_sources_verified_v2';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');cfg['inputs']['boundary_proof_strengthening']=ref(fix)
cfg.update(worker_module='verify_carrand_growth_saddle_sources_v2',worker_source=ref(new),algorithm_signature='carrand-complete-component-proof-v2-with-omitted-source-guard')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
