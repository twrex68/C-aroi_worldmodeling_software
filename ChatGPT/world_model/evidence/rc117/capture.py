"""Preserve complete F3 construction sources and exact external input bytes."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
import numpy,scipy,rasterio
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry,parse_place
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.terrain_quality import F3_SHA256,F3_ACCEPTANCE
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    ev=a.root/'ChatGPT/world_model/evidence';store=Path('F:/LP-terrain')
    data=a.root.parents[2]
    catalog=dict(schema='approved-construction-v1',id='LP-F3-v5',
        purpose='Immutable construction and input preservation; no descendant or class acceptance.',
        author_source='ChatGPT/world_model/obligations/records/F3_RECOVERY_ARCHITECTURE_2026-11-29.md',
        sources={},inputs=[],receipts={},runtime=dict(python=sys.version,numpy=numpy.__version__,scipy=scipy.__version__,
        rasterio=rasterio.__version__,gdal=rasterio.__gdal_version__,proj=rasterio.__proj_version__),
        archived_data_root='restart/approved-construction/LP-F3-v5/data-root',
        native_pitch_m=50.,construction_halo_m=8000.,original_round_closed=True)
    for short,commit in [('fv31/build.py','56e90e056'),('fv31/form.py','56e90e056'),('fv31/diagnose.py','56e90e056'),
        ('fv31/ownership.py','56e90e056'),('fv32/build.py','ec5fff7b6'),('fv32/relief.py','ec5fff7b6'),
        ('fv32/check.py','ec5fff7b6'),('fv32/map.py','ec5fff7b6'),('fv32/viewmap.py','ec5fff7b6'),('fv32/export.py','ec5fff7b6')]:
        relative='ChatGPT/world_model/evidence/'+short
        original=subprocess.check_output(['git','show',commit+':'+relative],cwd=a.root)
        assert hashlib.sha256(original).hexdigest()==file_identity(a.root/relative)['sha256'],short
        catalog['sources'][relative]=dict(identity=file_identity(a.root/relative),preserved_commit=commit)
    def add(root,relative,role):
        folder={'project':a.root,'data':data,'store':store}[root]
        entry=dict(root=root,path=relative,role=role,identity=file_identity(folder/relative))
        if not any(r['root']==root and r['path']==relative for r in catalog['inputs']):catalog['inputs'].append(entry)
        return entry
    for relative in ['fv31/export_r2/out/PUBLISHED.json','fv30/build_r3/out/BUILD.json','fv30/check_r4/out/CHECK.json',
        'fv31/build_r8/out/BUILD.json','fv32/build_r3/out/BUILD.json','fv32/check_r3/out/CHECK.json','rg28/EXTERNAL_RETENTION.json']:
        add('project','ChatGPT/world_model/evidence/'+relative,'recorded construction receipt')
    # Byte archival only: do not decode geography or terrain arrays here.
    original_data=[('v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz','6c1a2c01bce5cd41e06374ed5f52843feb4af416e8b450ce0fa4fa474ad10ab1'),
        ('v3_new_world/modeling/intermediates/rf1/fjord_regions_20260926_v2_lp/lp_fjord_regions.npz','30fff628f468cd5ae196837f565319ce4e646bd3301f83b45b31a2d90cfd573e'),
        ('v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json','c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d')]
    retained=0
    for relative,expected in original_data:
        identity=file_identity(data/relative);assert identity['sha256']==expected,relative
        target=store/catalog['archived_data_root']/relative
        if not target.exists():
            target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(data/relative,target);retained+=identity['bytes']
        assert file_identity(target)==identity
        add('data',relative,'geography/registration only; immutable original bytes')
        add('store',target.relative_to(store).as_posix(),'archived duplicate of exact geography/registration input')
    pubs=[load_json(ev/'fv31/export_r2/out/PUBLISHED.json'),load_json(ev/'fv32/export_r1/out/PUBLISHED.json')]
    v3=load_json(ev/'fv30/build_r3/out/BUILD.json');pubs.append(dict(manifest=v3['release']))
    for pub in pubs:
        manifest=load_json(store/pub['manifest']);entry=add('store',pub['manifest'],'signed retained release manifest')
        if 'sha256' in pub:assert entry['identity']['sha256']==pub['sha256']
        for relative,identity in manifest['files'].items():assert add('store',relative,'exact signed historical construction input')['identity']==identity
        catalog['receipts'][pub['manifest']]=entry['identity']
    profile=add('store','drainage/fjords/s13/carve-profiles-v1.npz','authored geometry and sectional controls')
    assert profile['identity']['sha256']=='ef4effce395a499715f4dfece6af02e614f62f0530e7d40ca4315ef8e641b354'
    for shard in ('rm005cp001','rm004cp001'):
        relative='releases/fjord-atlas-63dad9d9932539-'+shard+'.json'
        release=load_json(store/relative);add('store',relative,'v4 numerical ownership manifest')
        for name,identity in release['files'].items():assert add('store',name,'v4 numerical ownership input')['identity']==identity
    approved='terrain/fjord-review/LP-F3-531-v5-14a4da0f00/candidate.tif'
    assert file_identity(store/approved)['sha256']==F3_SHA256
    catalog['approval']=dict(obligation_id=F3_ACCEPTANCE,path=approved,identity=file_identity(store/approved),
        scope='Exact approved sample only; historical ancestors and new descendants inherit no approval.')
    catalog['limitations']=['Historical constructor uses statistical rock fabrics and a recorded local hollow repair, not a complete mechanical history.',
        'Historical reference-source metadata does not admit those sources for new class calibration.',
        'Replay is a fresh gated operation with current rulings; historical round stays closed.',
        'Map/export helpers depend on recorded views, fonts and arcpy; numerical reconstruction is isolated from publishing.']
    destination=a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json'
    destination.parent.mkdir(parents=True,exist_ok=True);write_new_json(destination,catalog)
    # Mandatory region lookups are reference inspection, not terrain dispatch.
    reg=Registry(str(data));lookups={}
    for place in ('74.3992725N 73.1863674E','LP-1','LP-R03'):
        spec,how=parse_place(reg,place);result=reg.check(spec)
        lookups[place]=dict(resolved_by=how,**result)
    old=load_json(ev/'fv32/OBLIGATIONS.json');accepted=[r['obligation_id'] for r in old['accept']]
    lookups['complete_historical_input_scope']=reg.check(dict(sheet='lp',bbox=[0,0,7572,8192]),accept=accepted)
    write_new_json(a.out/'LOOKUPS.json',lookups)
    from world_model.approved_construction import verify
    result=verify(a.root,data,store,destination)
    write_new_json(a.out/'PRESERVED.json',dict(catalog=dict(path=str(destination),**file_identity(destination)),
        archived_new_bytes=retained,world_arrays_decoded=False,verification=result,
        historical_scope_blockers=lookups['complete_historical_input_scope']['blocking']))
    print('Approved construction sources and exact inputs preserved; newly retained bytes:',retained)
    print('Historical-scope replay blockers:',lookups['complete_historical_input_scope']['blocking'])

if __name__=='__main__':dispatch(main)
