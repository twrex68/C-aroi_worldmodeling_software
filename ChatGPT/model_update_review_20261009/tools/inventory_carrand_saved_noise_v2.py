"""Metadata-only recursive inventory; no arrays loaded or new numerical work."""
from prepare_carrand_region143_context_v3 import ROOT,E,read,ref
from carrand_durable_metadata_v1 import save
names={'fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3','familyk16','familyk8','familyk4'}
providers=[];invalid=[];scanned=0
for folder in sorted((ROOT/E).glob('*noise*.work')):
    for path in sorted(folder.rglob('*.json')):
        rel=path.relative_to(ROOT).as_posix();scanned+=1
        try:d=read(rel)
        except (ValueError,UnicodeError) as exc:
            invalid.append(dict(path=rel,error=type(exc).__name__));continue
        if not isinstance(d,dict) or not d.get('passed'):continue
        if not all(k in d for k in ('spec','native_bbox','payload','driver_mean','driver_std','driver_moment_dtype')):continue
        name=d['spec']['id']
        if name not in names:continue
        providers.append(dict(id=name,native_bbox=d['native_bbox'],control=ref(rel),payload=d['payload'],spec=d['spec'],driver_mean=d['driver_mean'],driver_std=d['driver_std'],driver_moment_dtype=d['driver_moment_dtype'],global_float32_sha256=d.get('global_float32_sha256')))
spatial_ref=ref(E+'carrand_growth_spatial_measurements_v3.work/CARRAND_GROWTH_SPATIAL_MEASUREMENTS_v1.json')
spatial=read(spatial_ref['path']);coverage=[]
for row in spatial['regions']:
    box=row['native_bbox']
    for name in sorted(names):
        matching=[p for p in providers if p['id']==name and p['native_bbox'][0]<=box[0] and p['native_bbox'][1]>=box[1] and p['native_bbox'][2]<=box[2] and p['native_bbox'][3]>=box[3]]
        coverage.append(dict(initial_region=row['initial_region'],id=name,native_bbox=box,covering_controls=[p['control'] for p in matching]))
out=dict(passed=True,metadata_only=True,scanned_json=scanned,providers=providers,invalid_json=invalid,spatial=spatial_ref,coverage=coverage,covered_pairs=sum(bool(r['covering_controls']) for r in coverage),total_pairs=len(coverage),numerical_noise_verified=False,scope='Recursive controls in saved noise work folders. Full rectangular metadata coverage only; no array identity, recipe equivalence or global moments proof is implied. Partial mosaics not counted.')
save(E+'carrand_saved_noise_inventory_v2.json',out)
print({k:out[k] for k in ('scanned_json','covered_pairs','total_pairs')},'providers',len(providers),'invalid',len(invalid))
