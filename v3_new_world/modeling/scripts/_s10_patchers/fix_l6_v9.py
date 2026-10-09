from pathlib import Path
p = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\c1_l6_precip_v9.py")
s = p.read_text(encoding="utf-8")
a = '#!/usr/bin/env python3\n"""\nc1_l6_precip_v8.py'
assert s.count(a) == 1
s = s.replace(a, '#!/usr/bin/env python3\n"""\nc1_l6_precip_v9.py -- v8 + --lake-field (pass-2 lever A, R81): the freshwater fraction f_lake comes from\n'
              'L8\'s actual water bodies (c1_l8_lake_field_v1: ruled, standing, valley and terminal lakes at native resolution,\n'
              'aggregated to this grid) instead of the box-resampled 64-km physics mask. f_lake enters exactly where v8 used it:\n'
              'the evaporation source E = esat(T)(ocean + f_lake) and the lake-effect factor (1 + f_lake). Nothing else changes;\n'
              'without --lake-field it is v8.\n\nc1_l6_precip_v8.py', 1)
b = 'producer="c1_l6_precip_v8.py", change_from_v7='
assert s.count(b) == 1
s = s.replace(b, 'producer=Path(__file__).name, lake_field=a.lake_field, change_from_v7=', 1)
p.write_text(s, encoding="utf-8")
print("fixed")
