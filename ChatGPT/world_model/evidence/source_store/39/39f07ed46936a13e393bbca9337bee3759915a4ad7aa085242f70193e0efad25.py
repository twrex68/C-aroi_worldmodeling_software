"""Diagnose preparation-reference schemas without opening arrays."""
import json
from plan_carrand_native_assembly_v1 import E, ROOT, read, ref
from carrand_durable_metadata_v1 import save

plan=read(ref(E+'carrand_native_assembly_plan_v1.json'))
rows=[]
for row in plan['regions']:
    prep=read(row['preparation'])
    for key in ('primary','secondary'):
        part=read(prep['inputs'][key])
        if not part['passed'] or part['payload'] != prep['payloads'][key]:
            rows.append(dict(region=row['initial_region'],part=key,passed=part['passed'],
                part_reference=prep['inputs'][key],part_payload=part['payload'],verified_payload=prep['payloads'][key]))
result=dict(passed=False,exception='AssertionError comparing full payload-reference dictionaries in the metadata planner',
    failed_source=ref('ChatGPT/model_update_review_20261009/tools/plan_carrand_prepared_columns_v1.py'),
    failed_source_text=(ROOT/'ChatGPT/model_update_review_20261009/tools/plan_carrand_prepared_columns_v1.py').read_text(encoding='utf-8'),
    mismatches=rows,arrays_read=False,numerical_work_performed=False)
save(E+'carrand_prepared_column_schema_diagnostic_v1.json',result)
print(json.dumps(rows))
