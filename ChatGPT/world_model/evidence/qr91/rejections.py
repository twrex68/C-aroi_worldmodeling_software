"""Keep internally failed specimens diagnostic, without inventing author rulings."""
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/qr91')
    path=base/'diagnose_r1/out/DIAGNOSIS.json'
    diagnosis=load_json(path)
    experiments=[]
    for run in ('specimens_r1','specimens_r2'):
        assets=[r['elevation_source'] for r in diagnosis['rows'] if r['run']==run]
        assert len(assets)==6
        experiments.append(dict(run_id='qr91/'+run,source_path_pair=['qr91',run],
            decision='internally_rejected',author_rejection=False,
            reason='Repeated rills and missing terrain-family hierarchy. Not ready for author review.',
            assets=assets,diagnosis=dict(path=str(path),**file_identity(path))))
    target=a.root/'ChatGPT/world_model/profiles/worlds/cearoi/rejected_terrain_v1.json'
    write_new_json(target,dict(schema='rejected-terrain-assets-v1',experiments=experiments,
        purpose='Negative quality decisions only; cannot authorize new terrain or alter F3 approval.'))
    from world_model.terrain_quality import check_publication_sources,require_reusable
    for r in experiments:
        for asset in r['assets']:
            for renamed in (False,True):
                source=Path(asset['path']) if not renamed else Path('renamed-unrelated.bin')
                try:check_publication_sources({'terrain/x':(source,{k:asset[k] for k in ('sha256','bytes')})},{})
                except ValueError:pass
                else:raise AssertionError('Failed specimen remains publishable')
        try:require_reusable(dict(schema='terrain-quality-state-v1',origins=[dict(run_id=r['run_id'])],
            morphology_state='development'),'restart')
        except ValueError:pass
        else:raise AssertionError('Failed specimen remains restartable')
    write_new_json(a.out/'READBACK.json',dict(policy=file_identity(target),failed_assets=12,
        direct_and_renamed_asset_publications_refused=24,failed_origin_restarts_refused=2,
        author_rulings_unchanged=True,approved_F3_unchanged=True))
    print('Twelve internally failed analytical payloads excluded from reuse and publication.')


if __name__=='__main__':dispatch(main)
