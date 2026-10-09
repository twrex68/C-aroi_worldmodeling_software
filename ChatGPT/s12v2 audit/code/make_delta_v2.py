"""Preserve v1 including its empty results; correct its plain class constant in a new script."""
from pathlib import Path
p=Path(__file__).resolve().parent
src=(p/'delta_pilot_v1.py').read_text(encoding='utf-8')
assert 'np.isin(cls,[10,11])' in src
out=p/'delta_pilot_v2.py'
assert not out.exists()
out.write_text(src.replace('np.isin(cls,[10,11])','np.isin(cls,[12,11])').replace('delta_pilot_v1','delta_pilot_v2').replace('experiments/delta_v1','experiments/delta_v2'),encoding='utf-8')
