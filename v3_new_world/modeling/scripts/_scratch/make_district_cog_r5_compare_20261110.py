from pathlib import Path
p=Path(__file__).parent;s=(p/'district_cog_r4_compare_20261110.py').read_text(encoding='utf-8').replace('district_cog_r4_compare_20261110','district_cog_r5_compare_20261110').replace('district_cog_r4_proof_20261110','district_cog_r5_proof_20261110')
with (p/'district_cog_r5_compare_20261110.py').open('x',encoding='utf-8') as f:f.write(s)
