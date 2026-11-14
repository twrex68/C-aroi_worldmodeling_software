"""Compare the pre-repair and repaired adapters on identical temporary inputs.

REUSE CHECK: use the existing adapter fixture and stored 22-field checkpoint;
only load the pinned old Python source for this finite default-path comparison.
No real landscape is generated. Each 121-square field is at most 117128 bytes.
"""
import argparse,contextlib,hashlib,json,subprocess,traceback,types,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np

p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import world_model.district_carver as current
    regression=json.loads((a.root/'ChatGPT/world_model/tests/fixtures/morphology_failure_20261114.json').read_text())
    audit_path=a.root/regression['source']['path']
    assert hashlib.sha256(audit_path.read_bytes()).hexdigest()==regression['source']['sha256']
    audit=json.loads(audit_path.read_text())
    assert regression['metrics']=={key:audit['measurements']['final'][key] for key in current.METRICS}
    assert regression['ranges']=={key:audit['reference_ranges'][key]['bounds'] for key in current.METRICS}
    assert regression['complete_support'] is audit['phases']['final']['complete_contributor_support']
    revision='3096c586b95ba57577659d74ac323c050f41c4d7'
    paths=['ChatGPT/world_model/district_carver.py',
           'ChatGPT/world_model/tests/test_bounded_l2_selection.py']
    sources=[subprocess.check_output(['git','show',revision+':'+rel],cwd=a.root) for rel in paths]
    old=types.ModuleType('world_model._before_morphology_gate');old.__package__='world_model'
    exec(compile(sources[0],paths[0],'exec'),old.__dict__)
    fixture=types.ModuleType('world_model.tests._before_morphology_gate_test')
    fixture.__package__='world_model.tests';fixture.__file__=str(a.root/paths[1])
    exec(compile(sources[1],paths[1],'exec'),fixture.__dict__)
    repaired=current.execute;observed={}
    for label,execute in (('before',old.execute),('after',repaired)):
        captures=[]
        def capture(profile,root,out,**kwargs):
            state=execute(profile,root,out,**kwargs)
            commit=json.loads((out/'journal/commit-000001.json').read_text())
            with np.load(out/'journal'/commit['blob']['path'],allow_pickle=False) as fields:
                hashes={key:dict(shape=list(fields[key].shape),dtype=str(fields[key].dtype),
                    sha256=hashlib.sha256(fields[key].tobytes()).hexdigest()) for key in fields.files}
            stored=commit['state']
            assert stored==state
            captures.append(dict(status=state['status'],fields=hashes,generation=state['generation'],
                measurements=state['measurements'],comparisons=state['reference_comparisons'],
                scientific_acceptance=state['scientific_acceptance']))
            return state
        suite=unittest.TestSuite([fixture.BoundedL2SelectionTests(
            'test_explicit_adapter_publication_resume_and_recipe_custody')])
        with (a.out/(label+'_log.txt')).open('x',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log),patch.object(current,'execute',side_effect=capture):
            result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
        assert result.wasSuccessful() and not result.skipped and len(captures)==2
        assert captures[0]==captures[1]
        observed[label]=captures[0]
    before,after=observed['before'],observed['after']
    assert before['status']=='COMPUTED_UNREVIEWED'
    assert after['status']=='COMPUTED_HELD_MORPHOLOGY'
    for key in ('fields','generation','measurements','scientific_acceptance'):
        assert before[key]==after[key],key
    assert len(after['fields'])==22 and not after['scientific_acceptance']
    outside=[key for key,row in after['comparisons'].items()
             if row['value']<row['bounds'][0] or row['value']>row['bounds'][1]]
    assert len(outside)==4 and all(not row['inside'] for row in after['comparisons'].values())
    report=dict(passed=True,old_revision=revision,source_files=[dict(path=rel,
        sha256=hashlib.sha256(raw).hexdigest()) for rel,raw in zip(paths,sources)],
        exact_retained_fields=22,temporary_cells=121**2,old_status=before['status'],new_status=after['status'],
        generation_and_measurements_unchanged=True,resume_identical=True,failed_ranges=outside,
        fields=after['fields'],regression_matches_retained_audit=True,
        real_terrain_attempt=False,scientific_acceptance=False)
    (a.out/'VERIFY.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
