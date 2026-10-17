"""Read preparation sizes and original region-kind mappings without arrays."""
from prepare_carrand_region143_context_v3 import P,E,read
base=read(P+'carrand_remaining_preparation_part_1_v2.json')
bindings=read(base['inputs']['region_bindings']['path'])['regions']
print('LP bindings',[(k,r['kind'],r.get('province_kinds')) for k,r in bindings.items() if r.get('sheet')=='lp'])
sp=read(E+'carrand_growth_spatial_measurements_v3.work/CARRAND_GROWTH_SPATIAL_MEASUREMENTS_v1.json')
rows=[]
for r in sp['regions']:
    b=r['core_bbox'];rows.append((r['initial_region'],(b[1]-b[0])*(b[3]-b[2]),r['context_cells'],r['owned_cells']))
print('Largest cores',sorted(rows,key=lambda r:r[1],reverse=True)[:5]);print('Total core',sum(r[1] for r in rows),'total owned',sum(r[3] for r in rows))
