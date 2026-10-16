"""Read only the bound source/preparation schemas for the domain followup."""
import json
from prepare_carrand_region143_context_v3 import E,read

plan=read(E+'carrand_remaining_fit_columns_plan_v1.json')
for row in plan['regions']:
    if row['initial_region'] not in (4,12,121,143):continue
    prep=read(row['preparation']['path']);src=read(row['source']['path'])
    print(json.dumps(dict(region=row['initial_region'],source=row['source'],source_keys=list(src),
        source_fields=src.get('field_metadata',src.get('fields')),prep_inputs=prep['inputs'],
        secondary_fields=list(row['secondary_field_metadata'])),indent=2))
