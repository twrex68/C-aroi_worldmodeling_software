"""Bind every preserved prepared height column before fitting; metadata only."""
import datetime
import json
from plan_carrand_native_assembly_v1 import ROOT, E, ref, read
from carrand_durable_metadata_v1 import save


def build():
    assembly_ref=ref(E+'carrand_native_assembly_plan_v1.json')
    assembly=read(assembly_ref)
    rows=[]
    for row in assembly['regions']:
        prep=read(row['preparation'])
        assert prep['passed'] and prep['full_driver_prepared'] and all(prep['checks'].values())
        assert prep['native_bbox']==row['native_bbox'] and prep['owned_cells']==row['owned_cells']
        assert set(prep['payloads'])=={'primary','secondary'}
        parts={key:read(prep['inputs'][key]) for key in ('primary','secondary')}
        for key,part in parts.items():
            assert part['payload']==prep['payloads'][key]
            if not part['passed']:
                # The already-verified northern primary retained its failed
                # wrong-stage ceiling diagnostic. The independent adoption
                # proved a fresh exact replay, not a relabelled failed array.
                assert row['initial_region']==4 and key=='primary'
                assert [k for k,v in part['checks'].items() if not v]==['ceilings_above_start']
                assert prep['checks']['primary_failed_only_wrong_stage_ceiling_gate']
                assert prep['checks']['six_primary_arrays_replayed_exact']
                assert all(parts['secondary']['checks']['primary_replay_exact_'+k]
                           for k in ('zs','u','km','dmf','accf','ceil'))
        # Some original generations do not list field metadata. Do not infer
        # presence from those generations; the bounded array worker resolves it.
        field_meta={key:part.get('fields',{}) for key,part in parts.items()}
        rows.append(dict(initial_region=row['initial_region'], preparation=row['preparation'],
            native_bbox=row['native_bbox'],owned_cells=row['owned_cells'],
            primary_control=prep['inputs']['primary'],secondary_control=prep['inputs']['secondary'],
            payloads=prep['payloads'],field_metadata=field_meta,
            schema_presence_requires_array_inspection=not all(field_meta.values())))
    assert len(rows)==126 and sum(r['owned_cells'] for r in rows)==7098556
    return dict(passed=True,metadata_only=True,schema='carrand-prepared-height-columns-plan-v1',
        written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs=dict(assembly_inventory=assembly_ref),
        native_shape=assembly['native_shape'],expected_regions=126,expected_owned_cells=7098556,regions=rows,
        fields=dict(native_index='int64',initial_growth_region='int16',prepared_start_m='float32',
            prepared_ceiling_m='float64',fit_reference_m='float64',fit_reference_present='bool'),
        uncompressed_output_bytes=7098556*31,
        semantics='Only actual owned prepared values. Optional zs_fit is accompanied by an explicit presence mask; absent entries are NaN, never substitutes for terrain or an implied global branch. Original per-region dtypes must be retained and recoverable.',
        numerical_export_complete=False,whole_fits_complete=False,
        prerequisites='Original126 verified preparations are complete. Raw erosion completion is not needed to preserve these unchanged input columns. Real final fitting still requires terminal raw returns and whole context.')


if __name__=='__main__':
    result=build()
    dest=E+'carrand_prepared_height_columns_plan_v1.json'
    save(dest,result)
    print(json.dumps(dict(path=dest,regions=len(result['regions']),owned_cells=result['expected_owned_cells'],
        metadata_only=True,schemas_requiring_array_inspection=[r['initial_region'] for r in result['regions'] if r['schema_presence_requires_array_inspection']])))
