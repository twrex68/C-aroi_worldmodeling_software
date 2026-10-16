"""Read JSON and NPZ member names to diagnose large-region source schemas."""
import json
import zipfile
from prepare_carrand_region143_context_v3 import ROOT, P, E, read, ref, passed
from carrand_durable_metadata_v1 import save

rows = []
for stem in ('carrand_fit_region_143_segment_057_v2', 'carrand_fit_region_012_segment_002_v1'):
    receipt, receipt_ref = passed(stem)
    growth = read(receipt['result']['control']['path'])
    profile = read(P+stem+'.json')
    details = {}
    for key in ('regional_source', 'preparation', 'fine_grid', 'fine_start', 'source_verified'):
        reference = growth['inputs'].get(key)
        if not reference:
            continue
        assert ref(reference['path']) == reference
        d = read(reference['path'])
        item = dict(reference=reference, keys=list(d),
            scalars={k:v for k,v in d.items() if isinstance(v, (int, float, bool))},
            checks=d.get('checks'), inputs={k:v for k,v in d.get('inputs', {}).items()
                if k in ('source', 'regional_source', 'candidate', 'original_coverage', 'source_binding')})
        if d.get('payload'):
            item['payload'] = d['payload']
            with zipfile.ZipFile(ROOT/d['payload']['path']) as archive:
                item['members'] = archive.namelist()
        details[key] = item
    rows.append(dict(growth=receipt['result']['control'], receipt=receipt_ref,
        worker=profile['worker_source'], details=details))
result = dict(passed=True, metadata_only=True, regions=rows,
    limitation='Member names and prior control metadata only; no array values or new physical absence proof.')
save(E+'carrand_large_native_layout_diagnostic_v1.json', result)
print(json.dumps(result))
