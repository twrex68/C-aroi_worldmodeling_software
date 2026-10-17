"""Read-only review of class and physical-kind mutations."""
from prepare_carrand_region143_context_v3 import ROOT,T
for name in ['carrand_saral_terrain_reader_v%d.py'%i for i in range(1,15)]+['carrand_native_land_priority_v1.py','carrand_source_support_v2.py']:
    p=ROOT/T/name
    print('\n'+name)
    for i,line in enumerate(p.read_text(encoding='utf-8').splitlines(),1):
        if ('kind' in line or 'cls' in line or 'out[' in line) and '=' in line:print(i,line)
