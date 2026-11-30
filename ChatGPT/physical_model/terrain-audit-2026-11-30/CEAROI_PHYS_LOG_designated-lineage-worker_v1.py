"""Read designated lineage manifests; hash metadata only, never array payloads."""
import collections
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

MAIN = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
STORE = Path('F:/LP-terrain')
META = {'.json','.md','.py','.ps1','.txt'}
SEEDS = [
 ('F3_catalog','work','ChatGPT/world_model/approved_constructions/lp_f3_v5.json'),
 ('F3_replay','store','ChatGPT/world_model/evidence/rp118/replay_r1/out/REPLAY.json'),
 ('LP_geography_ledger','work','ChatGPT/world_model/obligations/records/out/LEDGER.json'),
 ('U8_LP_leverD_provenance','main','v3_new_world/modeling/intermediates/rf1/l8_routing_20260924_v16_p2d_lp/PROVENANCE.json'),
 ('U8_leverC_f7_freeze','main','v3_new_world/modeling/intermediates/rf1/climate_stage_freeze_20260924_exp_p2c_f7.json'),
 ('U8_LP_report','main','v3_new_world/modeling/intermediates/rf1/l8_routing_20260924_v16_p2d_lp/lp_l8_report.json'),
 ('Carrand_bed_approval','work','ChatGPT/world_model/profiles/carrand_named_lake_beds_approval_v1.json'),
 ('Carrand_surface_approval','work','ChatGPT/world_model/profiles/carrand_middle_elevation_approval_v1.json'),
 ('Carrand_reader_manifest','work','ChatGPT/world_model/profiles/carrand_saral_terrain_v17.json'),
 ('Carrand_beds_verification','work','ChatGPT/world_model/evidence/carrand_named_lake_beds_verified_v2.work/worker.json'),
 ('Carrand_composed_verification','work','ChatGPT/world_model/evidence/carrand_water_terrain_verified_v1.work/worker.json'),
 ('D109_current_lake_profile','work','ChatGPT/world_model/profiles/lp_d109_water_and_high_plains_v1.json'),
 ('D109_current_controls','work','ChatGPT/world_model/evidence/hv27/ACTIVE_CONTROLS.json'),
 ('D109_current_readback','work','ChatGPT/world_model/evidence/hv27/current_r1/out/CURRENT_READBACK.json'),
 ('LP_published_inventory','store','ChatGPT/world_model/evidence/fq48/PUBLISHED_FILES.json'),
 ('LP_879_readback','store','ChatGPT/world_model/evidence/fq48/check_r1/out/CHECK.json'),
 ('LP_storage_state','work','ChatGPT/world_model/evidence/PRODUCTION_STORAGE.json')]
SEEDS += [('bed_'+lake,'work','ChatGPT/world_model/evidence/carrand_named_lake_bed_'+lake+
           '_v3.work/CARRAND_'+lake.upper()+'_BED_v3.json') for lake in ('carrand','wuran','osul','saral')]
FIELDS = {'schema','schema_version','generation','id','date','author_date','approved','approval','scope','inputs',
 'sources','entries','code','freeze','outputs','reader','continuous_reader','accepted_lakes','payload','control',
 'review','receipts','reference','release','source_master','reference_identity','reference_verified','status',
 'all_tiles_verified','whole_fjord_coverage_complete','whole_lp_complete','production_expansion_held','manifests',
 'files','named_lake_beds','hydraulics_validated','completed_terrain_adopted','terrain_built','physical_pool_partition_approved',
 'exact_current_geometry_approved','all_terrain_and_stage_values_bit_exact','source_and_inputs_unchanged',
 'original_closed_round_unchanged','passed','checks','check_count','shape','origin_native_yx','reader_manifest',
 'source','lakes','approved_relative_beds','levels','active_map_numeric_sources','hydraulic_validation',
 'profile_sha256','registry_sha256','geographic_input_verified'}


def edges(value, field=''):
    if isinstance(value,dict):
        identity=value.get('identity',value)
        if isinstance(value.get('path'),str) and isinstance(identity,dict) and identity.get('sha256'):
            yield dict(field=field,path=value['path'],root=value.get('root'),sha256=identity['sha256'],
                       bytes=identity.get('bytes'),role=value.get('role'))
        for name,item in value.items():
            if name == 'environment':
                continue
            if isinstance(item,dict) and isinstance(name,str) and '/' in name:
                identity=item.get('identity',item)
                if isinstance(identity,dict) and identity.get('sha256'):
                    yield dict(field=field+'.'+name,path=name,sha256=identity['sha256'],bytes=identity.get('bytes'))
            yield from edges(item,field+'.'+name)
    elif isinstance(value,list):
        for index,item in enumerate(value):
            yield from edges(item,field+'['+str(index)+']')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    roots={'work':a.root,'main':MAIN,'data':MAIN,'project':a.root,'store':STORE}
    records=[]; counts=collections.Counter()
    for label,rootname,relative in SEEDS:
        path=roots[rootname]/relative
        if not path.is_file() and rootname=='work':
            path=MAIN/relative
        doc=load_json(path)
        selected={k:v for k,v in doc.items() if k in FIELDS}
        items=[]
        for edge in edges(selected):
            linked=Path(edge['path'])
            if linked.is_absolute():
                candidates=[linked]
            elif edge.get('root') in roots:
                candidates=[roots[edge['root']]/linked]
            elif label.startswith('LP_published'):
                candidates=[STORE/linked]
            else:
                candidates=[a.root/linked,MAIN/linked,STORE/linked]
            found=[]
            for candidate in dict.fromkeys(candidates):
                if candidate.is_file():
                    actual=dict(path=str(candidate),bytes=candidate.stat().st_size)
                    if candidate.suffix.lower() in META:
                        actual.update(file_identity(candidate))
                        actual['identity_state']='CURRENT_METADATA_HASH_MATCH' if actual['sha256']==edge['sha256'] else 'CURRENT_METADATA_HASH_MISMATCH'
                    else:
                        actual['identity_state']='PAYLOAD_HASH_RECORDED_NOT_REHASHED'
                        actual['listed_size_matches']=edge.get('bytes') is None or actual['bytes']==edge['bytes']
                    counts[actual['identity_state']]+=1
                    found.append(actual)
            if not found:
                counts['NO_LOCATED_COPY']+=1
            items.append(dict(declared=edge,located=found,closure='documentary edge only; transitive input graph not certified'))
        records.append(dict(label=label,path=str(path),current_metadata_identity=file_identity(path),
                            selected_metadata=selected,declared_edges=items))
    output=a.out/'CEAROI_PHYS_LOG_designated-lineages_v1.json'
    output.write_text(json.dumps(dict(records=records,edge_identity_counts=dict(counts),cells_decoded=0,
        payloads_rehashed=0,semantic_status='Designated documentary edge evidence, not a full transitive or v2 consistency certificate.'),
        ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(seeds=len(records),edge_identity_counts=dict(counts),output=file_identity(output))),flush=True)


if __name__ == '__main__':
    dispatch(main)
