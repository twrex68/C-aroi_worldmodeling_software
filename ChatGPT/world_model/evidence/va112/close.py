"""Verify independent evidence, pin producer inputs, and prepare round closure."""
import json
import shutil
from pathlib import Path

from world_model.evidence.va112.growth_audit import identity
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared


def pin(path):
    return dict(path=str(path),sha256=identity(path),bytes=path.stat().st_size)


def verify_manifest_pin(record):
    path=Path(record.get('saved',record.get('path')))
    found=pin(path)
    assert (found['sha256'],found['bytes'])==(record['sha256'],record['bytes'])
    return found


def load(path):
    return json.loads(path.read_bytes())


def main(args):
    assert declared.record()['declaration']['no_world_region']
    evidence=Path('F:/LP-terrain/ChatGPT/world_model/evidence')
    base=evidence/'va112'; tf=evidence/'tf111'
    owner_rows=[]; outcomes={}
    for job in load(base/'CONTROL.json')['jobs']:
        name=job['id']
        if name=='close_r1':continue
        receipt=base/(name+'_owner.result.json'); result=load(receipt)
        snapshot=base/(name+'_source.py'); source_pin=pin(snapshot)
        assert source_pin['sha256']==job['sha256']
        assert result['state']=='WORKER_EXITED' and result['exit_code']==0
        assert result['accounting']['active_processes']==0
        owner_rows.append(dict(job=name,receipt=pin(receipt),source=source_pin,
            start=pin(base/(name+'_owner.start.json')),
            gate=pin(base/(name+'_owner.obligations.json')),
            seconds=result['elapsed_seconds'],output_bytes=result['logical_output_bytes']))
        outcomes[name]=[pin(path) for path in sorted((base/name/'out').iterdir()) if path.is_file()]
    final=load(base/'continuous_r3/out/CONTINUOUS_AUDIT.json')
    good=final['records']
    assert len(good)==6 and all(r['valley_raised_native_cells']==0 and r['valley_components_8neighbor']==3 for r in good)
    assert sum(r['total_native_cells'] for r in good)==1677318
    assert sum(r['valley_native_cells'] for r in good)==97574
    assert all(r['first_contact']['contact_count']==r['first_contact']['outlet_count_receiving_land_runoff'] for r in good)
    assert all(p['valley_cells']==p['inside_native_cells'] and not p['native_cells_raised']
               for r in good for values in r['reach_floor_samples'].values() for p in values)
    bad=load(base/'continuous_r2/out/CONTINUOUS_AUDIT.json')['records']
    assert all(r['grade']['maximum_floor_change_m']>240. for r in bad if r['family']=='sharp_alpine')
    assert max(r['grade']['max_raise_m'] for r in good)>441.
    export=load(base/'export_r1/out/RASTER_READBACK.json')
    assert len(export['records'])==3 and export['same_solve_window_readback'] and not export['constructor_resume_execution']

    source_manifests={}
    for name in ('build_r1','growth_r1','growth_r2','continuous_r3','continuous_r4','continuous_r5'):
        path=tf/name/'out/TERRAIN.json'; data=load(path)
        source_manifests[name]=dict(manifest=pin(path),sources=[verify_manifest_pin(p) for p in data['sources']],
                                   arrays=[verify_manifest_pin(r['file']) for r in data['records']])
    path=tf/'export_r1/out/EXPORT.json'; data=load(path)
    assert not data['F3_qualified'] and not data['author_acceptance'] and data['production_expansion_held']
    source_manifests['export_r1']=dict(manifest=pin(path),
        rasters=[verify_manifest_pin(row[key]) for row in data['outputs'] for key in ('elevation','shaded_relief')],
        comparison=verify_manifest_pin(data['comparison']),
        reference_F3=verify_manifest_pin(data['reference_F3']),reference_boulder=verify_manifest_pin(data['reference_boulder']))
    report=args.root/'ChatGPT/world_model/evidence/va112/REPORT.md'
    shutil.copyfile(report,base/'REPORT.md')
    source_folder=base/'audit_sources'; source_folder.mkdir(exist_ok=True)
    source_edits={}
    for path in report.parent.glob('*.py'):
        copy=source_folder/path.name
        shutil.copyfile(path,copy)
        source_edits[path.name]=pin(copy)
    write(args.out/'CLOSURE.json',dict(status='CLOSED_WITH_EXPLICIT_QUALITY_HOLDS',
        report=pin(base/'REPORT.md'),producers=source_manifests,verification_outputs=outcomes,
        owners=owner_rows,current_audit_sources=source_edits,all_audited_jobs_successful=True,
        candidate_stage='diagnostic terrain',author_acceptance=False,F3_qualified=False,
        production_use_allowed=False,no_world_cells=True,constructor_resume_execution=False,
        retained_diagnoses=['Initial manufactured relief repeated parallel sweep geometry and exported stale process area.',
            'Growth creates a dry grade inversion at the receiving plane and concentrates runoff at the southeast corner.',
            'The fixed erosion step removes a numerical veto, while strong directional fingers and a 960.87 m bank cut remain.',
            'Narrower continuous-bank r4 produces a sampled gap at alpine twig 22 and lifts its floor by 240.85 m.',
            'Continuous r5 restores all visible reach floor samples. Large dry fills and morphological deficiencies remain.',
            'The initial shell-only attempt stopped when the sandbox could not launch Python. No owner began.']))


if __name__=='__main__':
    dispatch(main)
