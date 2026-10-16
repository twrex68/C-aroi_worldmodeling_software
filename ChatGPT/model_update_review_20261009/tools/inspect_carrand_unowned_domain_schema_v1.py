"""Inspect saved field schemas without opening numerical arrays."""
import json
from prepare_carrand_region143_context_v3 import E,read

p=read(E+'carrand_prepared_height_columns_plan_v1.json')
rows=[]
for row in p['regions']:
    fields=row['field_metadata']['secondary']
    rows.append(dict(region=row['initial_region'],explicit_domain='post_saddle_domain' in fields,
        primary_fields=list(row['field_metadata']['primary']),secondary_fields=list(fields)))
print(json.dumps(dict(regions=len(rows),without_explicit_domain=[r for r in rows if not r['explicit_domain']],
    with_explicit_domain=sum(r['explicit_domain'] for r in rows)),indent=2))
