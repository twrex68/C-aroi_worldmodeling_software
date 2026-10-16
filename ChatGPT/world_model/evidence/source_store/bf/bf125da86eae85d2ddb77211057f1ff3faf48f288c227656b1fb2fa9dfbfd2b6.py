"""Bind remaining owned-cell fitting fields without opening terrain arrays."""
import datetime
import json
from plan_carrand_native_assembly_v1 import ROOT,E,ref,read
from carrand_durable_metadata_v1 import save

PACKS={
    'secondary':[
        ('upl_tr','transient_upland','bool'),('phc_hills','plateau_hill','bool'),
        ('phc_bgp','plateau_background_m','float64'),('hh_excl','hill_headroom_excluded','bool'),
        ('ps_rel','pass_released','bool'),('ps_crest','pass_crest','bool'),
        ('ps_spur','pass_spur','bool'),('ps_wapp','pass_approach_weight','float64')],
    'upland_source':[
        ('cls','source_class','uint8'),('upl_type','source_upland_type','uint8'),
        ('upl_group','source_upland_group','int32'),('upl_mean','source_upland_mean_m','float64'),
        ('upl_peak','source_upland_peak_m','float64')],
    'stamp_source':[
        ('carrand_reference_m','source_reference_m','float64'),
        ('lone_target','source_lone_target_m','float64'),('pass_col','source_pass_col_m','float64')],
}


def build():
    previous_ref=ref(E+'carrand_prepared_height_columns_plan_v1.json');previous=read(previous_ref)
    height_proof_ref=ref(E+'carrand_prepared_height_columns_v1_verified.work/CARRAND_PREPARED_HEIGHT_COLUMNS_VERIFIED_v1.json')
    proof=read(height_proof_ref);assert proof['passed'] and proof['prepared_height_columns_verified']
    assert proof['inputs']['plan']==previous_ref
    rows=[];presence={key:dict(present=[],absent=[]) for key,_,_ in PACKS['secondary']}
    for row in previous['regions']:
        prep=read(row['preparation'])
        source_ref=prep['inputs'].get('regional_source',prep['inputs'].get('source'))
        assert source_ref
        source=read(source_ref);assert source['passed']
        b=row['native_bbox'];sb=source['native_bbox']
        assert sb[0]<=b[0]<b[1]<=sb[1] and sb[2]<=b[2]<b[3]<=sb[3]
        layout='rectangular' if source.get('payload') else 'native_index_tiles'
        if layout=='native_index_tiles':assert row['initial_region']==4 and 'background_tiles' in source
        metadata=row['field_metadata']['secondary'];assert metadata
        for key in presence:
            presence[key]['present' if key in metadata else 'absent'].append(row['initial_region'])
        rows.append(dict(initial_region=row['initial_region'],preparation=row['preparation'],
            native_bbox=b,owned_cells=row['owned_cells'],payloads=row['payloads'],source=source_ref,
            source_layout=layout,secondary_field_metadata=metadata))
    assert len(rows)==126
    return dict(passed=True,metadata_only=True,schema='carrand-remaining-fit-columns-plan-v1',
        written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        inputs=dict(height_plan=previous_ref,height_columns_verified=height_proof_ref),
        native_shape=previous['native_shape'],expected_regions=126,expected_owned_cells=7098556,
        packs={name:[dict(source=key,output=out,dtype=dt) for key,out,dt in fields] for name,fields in PACKS.items()},
        regions=rows,secondary_field_presence=presence,
        uncompressed_byte_bounds={name:7098556*size for name,size in dict(secondary=33,upland_source=32,stamp_source=34).items()},
        semantics='Own-cell records only, aligned with the verified height vector. Secondary optional fields keep an explicit uint8 presence bitset by listed field order. Absent booleans store false and absent floats store NaN solely as unavailable placeholders; they do not select a global driver branch. Original per-region dtypes are retained. Source fields are required, never fabricated.',
        complete_fitting_state=False,whole_fits_complete=False,
        scope='All126 original source/preparation bindings for remaining owned fitting masks, upland controls and stamp targets. Unowned context, full component/pass geometry, terminal growth and numerical fitting remain required.')


if __name__=='__main__':
    result=build();dest=E+'carrand_remaining_fit_columns_plan_v1.json';save(dest,result)
    print(json.dumps(dict(path=dest,regions=len(result['regions']),
        field_presence={k:{j:len(v) for j,v in row.items()} for k,row in result['secondary_field_presence'].items()},
        uncompressed_byte_bounds=result['uncompressed_byte_bounds'])))
