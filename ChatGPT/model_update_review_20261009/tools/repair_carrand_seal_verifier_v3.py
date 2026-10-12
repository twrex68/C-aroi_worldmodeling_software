"""Use the complete bound six-feature control pack in overlapping proof windows."""
import ast, json
from pathlib import Path
T=Path(__file__).parent;R=T.parents[2];P=R/'ChatGPT/world_model/profiles'
s=(T/'verify_carrand_receiving_seals_v2.py').read_text(encoding='utf-8')
s=s.replace('carrand_receiving_seal_verify_v2.json','carrand_receiving_seal_verify_v3.json')
s=s.replace('output = {}; total = 0; rows = []','output = {}; all_selected = set(); rows = []')
s=s.replace("mask = on[SEALS.MASK]; total += int(mask.sum())\n        checks['source_mask_matches_all_26_cells'] &= np.array_equal(mask, saved[key + 'release'])", "mask = on[SEALS.MASK]\n        my, mx = np.nonzero(mask); all_selected.update(((my+y0)*8192+mx+x0).tolist())\n        checks['source_mask_matches_all_26_cells'] &= set(((my+y0)*8192+mx+x0).tolist()).issubset(set(seal['release_global_native_index']))")
first=s.index("        f = feature[row['id']]; prefix = row['id'] + '__'")
last=s.index('        g = geom.geom_grid(',first)
s=s[:first]+'''        h, w = cls.shape; yy, xx = np.mgrid[:h, :w]
        count = np.zeros(cls.shape, np.int32); radius_sum = np.zeros(cls.shape); floor_sum = np.zeros(cls.shape)
        # The real consumer combines every control in the pack before profiling.
        # Two local windows overlap other selected links; one-feature fixtures
        # cannot exercise a mask that correctly includes those other links.
        for f in control['features']:
            prefix = f['id'] + '__'; cf = dense[prefix + 'centre_frac']; st = f['stations']
            sampled = dict(y=dense[prefix + 'centre_y'], x=dense[prefix + 'centre_x'],
                           radius=.5*np.interp(cf, [s['frac'] for s in st], [s['width_km'] for s in st]),
                           depth=np.interp(cf, [s['frac'] for s in st], [s['depth_m'] for s in st]))
            part = raster.stamp(sampled, box)
            count += part['count']; radius_sum += part['radius']*part['count']
            floor_sum += (f['receiving_level_m']-part['depth'])*part['count']
        stamp = dict(trunk=count>0, count=count, radius=radius_sum/np.maximum(count,1))
        floor = np.where(count>0, floor_sum/np.maximum(count,1), np.nan)
        zD = (max(f['receiving_level_m'] for f in control['features']) + 100. + .7*yy + .3*xx).astype(float)
''' +s[last:]
s=s.replace("checks['source_mask_matches_all_26_cells'] &= total == 26", "total = len(all_selected)\n    checks['source_mask_matches_all_26_cells'] &= total == 26 and all_selected == set(seal['release_global_native_index'])")
s=s.replace("release_cells=int(mask.sum()), source_protection_unchanged=True", "window_release_cells=int(mask.sum()), source_protection_unchanged=True")
s=s.replace('on six registered native windows with exact controls.', 'on six registered native windows with the full bound control pack in each overlap.')
ast.parse(s)
with (T/'verify_carrand_receiving_seals_v3.py').open('x',encoding='utf-8',newline='\n') as f:f.write(s)
p=json.loads((P/'carrand_receiving_seal_verify_v2.json').read_text(encoding='utf-8'))
p['verifier_correction']='Use the complete six-feature control pack in every overlapping local window, and count the union of selected native cells instead of duplicated local occurrences. Producers and the 26-cell contract are unchanged.'
with (P/'carrand_receiving_seal_verify_v3.json').open('x',encoding='utf-8') as f:json.dump(p,f,indent=2);f.write('\n')
print('Prepared overlapping-window verification using the complete bound control pack')
