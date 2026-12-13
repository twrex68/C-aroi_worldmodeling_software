"""Publish the current fjord control index alongside its specific physical overrides."""
import json
import hashlib
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import load_json,file_identity

def publish_network(store,work,policy,model,atlas,view):
    previous_versions={}
    for path in (store/'restart/fjords/s13').glob('network-production-v*.json'):
        token=path.stem.rsplit('v',1)[-1]
        if token.isdigit():previous_versions[int(token)]=path
    base='restart/fjords/s13/network-production-v3.json';source=load_json(store/base)
    material=[file_identity(Path(__file__)),file_identity(store/view['gis_mosaic']),file_identity(store/view['upper_valleys']),declared.record()['registry_sha256'],atlas['index']]
    key=hashlib.sha256(json.dumps(material,sort_keys=True).encode()).hexdigest()
    for path in previous_versions.values():
        prior=load_json(path)
        if prior.get('build_identity')==key:
            for name,expected in prior['active_files'].items():assert file_identity(store/name)==expected
            return path.relative_to(store).as_posix()
    last=max(previous_versions);version=last+1
    prev=previous_versions[last].relative_to(store).as_posix()
    profile='drainage/fjords/s13/carve-profiles-v1.npz'
    with np.load(store/profile) as data:
        offsets=data['feature_offsets'][:-1]
        root=data['root_index'];parent=data['parent_index'];stage=data['stage_m'];floor=data['floor_m'][offsets]
        reference=np.flatnonzero(data['feature_id']=='LP_trunk_795').item()
        local=root==reference;forms=data['wet_role']
        assert local.sum()==76 and np.isfinite(stage).all() and np.isfinite(floor).all()
    with np.load(store/source['receiving_datum']) as old:
        datum={x:old[x] for x in old.files}
    aliases='restart/fjords/s13/f4-f5-989-1192-crossover-v1.json'
    cross=load_json(store/aliases)
    omit=np.zeros(len(root),bool);omit[cross['omit_slots']]=True
    assert omit.sum()==109
    patch='drainage/fjords/s13/f4-f5-canonical-profiles-v1.npz'
    with np.load(store/patch) as fixed:
        slots=fixed['feature_index'];offset=fixed['feature_offsets'][:-1]
        assert len(slots)==56 and not omit[slots].any()
        root[slots]=fixed['root_index'];parent[slots]=fixed['parent_index']
        floor[slots]=fixed['floor_m'][offset];stage[slots]=fixed['stage_m']
        end_bed=fixed['floor_m'][fixed['feature_offsets'][1:]-1]
        forms[slots]=np.where(floor[slots]>=stage[slots],3,np.where(end_bed>=stage[slots],2,1))
        assert np.all(root[slots]==cross['physical_group_root'])
    datum.update(root_index=root,parent_index=parent,receiving_stage_m=stage,construction_mouth_or_junction_floor_m=floor,first_floor_relative_to_stage_m=floor-stage,wet_profile_role=forms,d121_revised_valley_family=local,omitted_duplicate_guide=omit)
    path=work/'current-datum.npz';np.savez_compressed(path,**datum);dname=f'drainage/fjords/s13/current-receiving-datum-v{version}.npz'
    registry=model/'obligations/REGISTRY.json';approved=declared.record()['registry_sha256'];assert file_identity(registry)['sha256']==approved
    reg_name='restart/whole-LP/registry-'+approved[:16]+'.json'
    rows=load_json(registry)['obligations']
    assert sum(row['obligation_id']=='OBL-D121-LP-F4-795-DRY-GLACIAL-VALLEY' for row in rows)==1
    current=f'restart/fjords/s13/network-production-v{version}.json'
    files={dname:(path,file_identity(path)),reg_name:(registry,file_identity(registry))}
    q=dict(schema='lp-fjord-network-active-v4',previous_production_index=prev,source_geometry_index=source['geometry_index'],geometry_index=source['geometry_index'],
           active_registry_sha256=approved,registry_file=reg_name,source_registry_sha256=source['source_registry_sha256'],
           shoreline_index=source['shoreline_index'],active_coast_faces=source['active_coast_faces'],receiving_datum=dname,construction_profiles=profile,
           current_stage_count=len(stage),missing_receiver_stages=0,explicit_parent_links=int((parent>=0).sum()),scope='All five LP plates. The eight inland or marine datums are receiving levels. Wet profiles become exposed where the inland-rising floor reaches the datum. D-121 is the site-specific exception.',
           archived_relative_depths='source_depth_below_receiving_m is historical. Use first_floor_relative_to_stage_m for present construction outside the D-121 override.',
           active_fjord_terrain=atlas['index'],current_fjord_gis=view['gis_mosaic'],specific_inland_dry_valley=view['present_inlet'],local_dry_flanks=view['revised_dry_banks'],exposed_dry_valley_floors=view['upper_valleys'],
           shoreline_source='restart/fjords/r13-shoreline-sources/REVISED.png',revised_mouths=[f'restart/fjords/r13-{i}/revised-grid.json' for i in (1,2)],
           side_bay_stages='drainage/fjords/s13/side-bay-local-stages.npz',protected_fairway='restart/inland/index.json',older_junctions=atlas['older_junctions'])
    q['canonical_f4_f5_wet_tiles']=view['corrected_wet_index']
    q['build_identity']=key
    q['control_index_version']=version
    q['terrain_obligations']=len(rows)
    q['general_fjord_terrain']=q['active_fjord_terrain']
    q['active_fjord_terrain']=view['corrected_wet_index']
    q['source_slots_retained']=len(root)
    q['omitted_coincident_f5_controls']=int(omit.sum())
    q['active_distinct_control_slots']=int((~omit).sum())
    q['plate_crossover_source_ownership']=aliases
    q['canonical_profiles_for_reattached_paths']=patch
    q['canonical_wet_mosaic']=view['corrected_wet_mosaic']
    q['wet_tile_precedence']='Read the five-plate base with the F4/F5 replacement regions. Each replacement covers its complete region, including any cells where the removed duplicate formerly made water.'
    q['dry_tile_precedence']='Use the current verified upper-valley elevations and fine receivers on their footprint. At LP_trunk_795 use the separate short-inlet, present-day dry valley and sidewall files. The historical glacial profile there does not define present water.'
    upper=load_json(store/view['upper_valleys'])
    q['active_procedural_upper_branches']=[rec['source_id'] for rec in upper.get('active_generated_arms',[])]
    q['active_procedural_upper_courses']=view['upper_valleys']
    use=[profile,aliases,q['canonical_profiles_for_reattached_paths'],atlas['index'],view['corrected_wet_index'],view['corrected_wet_mosaic'],view['gis_mosaic'],view['present_inlet'],view['revised_dry_banks'],view['upper_valleys'],q['side_bay_stages'],*q['revised_mouths']]
    q['active_files']={name:file_identity(store/name) for name in use};q['active_files'].update({name:ref for name,(_,ref) in files.items()})
    doc=work/'active-fjords.json';doc.write_text(json.dumps(q,indent=2)+'\n',encoding='utf-8');files[current]=(doc,file_identity(doc))
    publish(store,f'northern-fjord-construction-index-v{version}',files,dict(current_index=current,registry=reg_name,production_mosaic=view['gis_mosaic'],features=len(root),locally_overridden=int(local.sum())),policy,work)
    assert load_json(store/current)==q
    return current
