"""Retire exact regenerable work packets after the selected restart and their identifying evidence have passed."""
import os
from pathlib import Path
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    checks=sorted(HERE.glob('verify_r*/out/CHECK.json'))
    selected=load_json(checks[-1]);publication=load_json(sorted(HERE.glob('export_r*/out/PUBLISHED.json'))[-1])
    assert publication['vrt']==selected['vrt']
    selected_sections=checks[-1].with_name('SECTIONS.json');selected_footprint=checks[-1].with_name('DISJOINT.json')
    assert load_json(selected_sections)['published']==publication['vrt']
    assert load_json(selected_footprint)['northern_divergent_arm']['overlap_dry_samples']==0
    assert (HERE/'edges_r1/out/EDGES.json').exists()
    manifest=load_json(store/publication['release']['manifest'])
    selected_restart=next(store/key for key in manifest['files'] if key.endswith('terrain-and-drainage.npz'))
    assert file_identity(selected_restart)==load_json(HERE/'refine_r10/out/TERRAIN.json')['packed']
    all_jobs=['carve_r1']+[f'refine_r{i}' for i in range(1,11)]
    durable={'carve_r1':1,'refine_r1':2,'refine_r2':3,'refine_r8':9,'refine_r10':11}
    inspect={3:'preview_r1',4:'preview_r2',5:'preview_r3',6:'preview_r4',8:'preview_r5',10:'preview_r6'}
    records=[]
    for job in all_jobs:
        evidence=HERE/job/'out/TERRAIN.json';packet=evidence.with_name('TERRAIN.npz')
        assert packet.resolve().parent==(HERE/job/'out').resolve()
        checkpoint=load_json(evidence)
        assert checkpoint['status']=='PASS' and (HERE/(job+'_source.py')).is_file()
        identity=file_identity(packet)
        assert identity==checkpoint['packed']
        row=dict(job=job,identity=identity,source=file_identity(HERE/(job+'_source.py')),measurements=file_identity(evidence))
        if job in durable:
            external=store/f'restart/hill-country/19-63-v{durable[job]}/terrain-and-drainage.npz'
            assert file_identity(external)==identity
            row.update(verified_copy=str(external))
        if job.startswith('refine_r'):
            n=int(job[8:])
            if n in inspect:row.update(native_view=file_identity(HERE/inspect[n]/'out/RELIEF.json'))
            if n in (7,9):
                finish=load_json(HERE/f'refine_r{n+1}/out/TERRAIN.json')
                assert finish['rounded_divides']['source']==file_identity(evidence)
                row.update(used_by=f'refine_r{n+1}')
        records.append(row)
    guides=[]
    selected_controls=next(store/key for key in manifest['files'] if key.endswith('curved-tributary-bed-grades.npz'))
    for check in sorted(HERE.glob('controls_r*/out/NETWORK.json')):
        source=check.with_name('TRIBUTARIES.npz');identity=file_identity(source)
        assert identity==load_json(check)['controls']
        job=check.parents[1].name
        assert source.parent.resolve()==(HERE/job/'out').resolve()
        item=dict(job=job,identity=identity,measurements=file_identity(check))
        if identity==file_identity(selected_controls):item['verified_copy']=str(selected_controls)
        guides.append(item)
    assert any('verified_copy' in g for g in guides)
    # Verify the entire planned retirement and retained reporting before removing any exact packet.
    write(args.out/'CHECKED.json',dict(status='VERIFIED',files=records,guide_packets=guides))
    for rec in records:
        file=HERE/rec['job']/'out/TERRAIN.npz'
        assert file.resolve().is_relative_to(HERE.resolve()) and file.name=='TERRAIN.npz' and file_identity(file)==rec['identity']
        file.unlink()
    for item in guides:
        file=HERE/item['job']/'out/TRIBUTARIES.npz'
        assert file.resolve().is_relative_to(HERE.resolve()) and file.name=='TRIBUTARIES.npz' and file_identity(file)==item['identity']
        file.unlink()
    write(args.out/'RETIREMENT.json',dict(status='PASS',count=len(records)+len(guides),guide_packets=guides,
         local_bytes_regenerable=sum(row['identity']['bytes'] for row in records+guides),
         backed_by_verified_immutable_copy=[q['job'] for q in records if 'verified_copy' in q],
         selected_vrt=publication['vrt'],selected_restart=str(selected_restart),selected_archive=file_identity(selected_restart),retired=records))
if __name__=='__main__':dispatch(main)
