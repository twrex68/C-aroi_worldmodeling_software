"""In-memory qualification of admission evidence; no terrain or reference fixtures written."""
import copy, hashlib, json, types
from pathlib import Path
from unittest.mock import patch
import s13_complete_v6 as C

def run():
    base=Path(__file__).resolve().parent
    paths={k:str(base/(k+'.json')) for k in ('contract','before','after','asset','terrain')}
    sha='a'*64
    asset=lambda p:dict(path=p,sha256=sha)
    family='plains/humid_dissected';cmd=['test-producer'];digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    refs=[dict(id='ref'+str(i),example_key='place'+str(i),source_url='https://example.test/data',
          bounds_wgs84=[i,0,i+1,1],vertical_datum='test',native_resolution_m=30,effective_resolution_m=2000,
          family_match='test only',limitations='synthetic qualification',geographic_region='region'+str(i%3),
          high_fidelity_reviewed=True,dem=dict(path=str(base/('dem'+str(i))),sha256=str(i)*64),scientific_image=asset(paths['asset'])) for i in range(6)]
    process={k:'qualification only' for k in ('geological_context','structure_and_lithology','climate_and_water',
        'process_sequence','sediment_sources_and_sinks','boundary_conditions','time_and_length_scales','resolution_limits','primary_sources')}
    row=dict(families=[family],coverage_reviewed=True,family_inventory=asset(paths['asset']),reference_usage_ledger=asset(paths['asset']),
             process_model=process,before=asset(paths['before']),after=dict(path=paths['after']),
             seed_adaptation={family:dict(reference_ids=['ref0'],exact_copy=False,transform='conditioned seed adaptation',
               geography_binding='test',reuse_limits='test',selection_rationale='test')})
    contract=dict(schema='earth-reference-lifecycle-v1',families={family:refs},stages={'stageF':row})
    comparison={r['id']:dict(matched_physical_scale=True,matched_effective_resolution=True,metrics={'rms':1},topology={'branches':1},
          visual_reviewed=True,morphology_pass=True,comparison_image=asset(paths['asset'])) for r in refs}
    before=dict(stage='stageF',phase='before',command_sha256=digest(cmd),reference_set_sha256=digest({family:refs}),
                terrain=[asset(paths['terrain'])],input_hashes={paths['terrain']:sha},comparisons={family:comparison})
    after=copy.deepcopy(before);after['phase']='after';after['seed_transformation_checks']={family:dict(passed=True,method='test',measurements={'repeat':0},cross_region_repetition_checked=True)}
    after['output_artifacts']={paths['terrain']:sha}
    original=(contract,before,after);results=[]
    def check(name,mutate,phase='before',pass_expected=False,outputs=None,inputs=None):
        cfg,pre,post=copy.deepcopy(original);mutate(cfg,pre,post)
        docs={paths['contract']:cfg,paths['before']:pre,paths['after']:post}
        def hashfile(p):
            return p.name[-1]*64 if p.name.startswith('dem') else sha
        with patch.object(Path,'resolve',lambda self,strict=False:self),patch.object(Path,'is_file',return_value=True),\
             patch.object(Path,'stat',return_value=types.SimpleNamespace(st_size=10)),\
             patch.object(Path,'read_text',lambda self,**kw:json.dumps(docs[str(self)])),patch.object(C,'sha256_file',hashfile):
            try:C.earth_reference_evidence(paths['contract'],'stageF',phase,cmd,outputs,inputs,base);passed=True;reason='passed'
            except (ValueError,KeyError):passed=False;reason='held'
        assert passed==pass_expected,(name,reason)
        results.append(dict(test=name,passed=True,expected_admission=pass_expected))
    check('valid pre evidence',lambda *x:None,pass_expected=True)
    check('valid post evidence',lambda *x:None,'after',True,{paths['terrain']:sha})
    check('five references refused',lambda c,p,q:c['families'][family].pop())
    check('unknown or broad family refused',lambda c,p,q:c['stages']['stageF'].update(families=['plains']))
    check('duplicate geography refused',lambda c,p,q:c['families'][family][1].update(example_key='place0'))
    check('exact-copy seed refused',lambda c,p,q:c['stages']['stageF']['seed_adaptation'][family].update(exact_copy=True))
    check('missing process model refused',lambda c,p,q:c['stages']['stageF'].update(process_model={}))
    check('incomplete comparison refused',lambda c,p,q:p['comparisons'][family].pop('ref0'))
    check('failed visual result refused',lambda c,p,q:q['comparisons'][family]['ref0'].update(morphology_pass=False),'after')
    check('missing cross-region repetition check refused',lambda c,p,q:q['seed_transformation_checks'][family].update(cross_region_repetition_checked=False),'after')
    check('wrong output refused',lambda *x:None,'after',False,{paths['terrain']:'b'*64})
    check('wrong command refused',lambda c,p,q:p.update(command_sha256='b'*64))
    check('valid actual input binding',lambda *x:None,pass_expected=True,inputs={paths['terrain']:sha})
    check('wrong actual input refused',lambda *x:None,inputs={paths['terrain']:'b'*64})
    check('unrelated compared terrain refused',lambda c,p,q:p.update(input_hashes={paths['asset']:sha}),inputs={paths['asset']:sha})
    check('thirteen references refused',lambda c,p,q:c['families'][family].extend(copy.deepcopy(c['families'][family])+[copy.deepcopy(c['families'][family][0])]))
    check('duplicate DEM refused',lambda c,p,q:c['families'][family][1].update(dem=copy.deepcopy(c['families'][family][0]['dem'])))
    check('missing scientific image refused',lambda c,p,q:c['families'][family][0].update(scientific_image=None))
    check('changed DEM refused',lambda c,p,q:c['families'][family][0]['dem'].update(sha256='b'*64))
    check('missing inventory review refused',lambda c,p,q:c['stages']['stageF'].update(coverage_reviewed=False))
    check('uncovered stage refused',lambda c,p,q:c['stages'].clear())
    check('missing output identity refused',lambda c,p,q:q.pop('output_artifacts'),'after',outputs={paths['terrain']:sha})
    for changed in (False,True):
        rec=dict(parameters=dict(earth_before={'a':sha},earth_after={'b':sha if not changed else 'b'*64}))
        with patch.object(Path,'read_text',return_value=json.dumps(rec)):
            try:C.earth_reference_reuse(base,{'a':sha},{'b':sha});passed=True
            except ValueError:passed=False
        assert passed is not changed
        results.append(dict(test='reuse changed evidence refused' if changed else 'reuse exact binding',passed=True))
    print(json.dumps(dict(passed=True,checks=results,major_classes=len(C.EARTH_TERRAIN_SUBCLASSES),subclasses=sum(map(len,C.EARTH_TERRAIN_SUBCLASSES.values())),limitation='Structural evidence qualification, not morphology acceptance or simulation.'),indent=2))

if __name__=='__main__':run()
