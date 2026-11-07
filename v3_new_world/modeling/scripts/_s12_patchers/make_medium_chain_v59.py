"""Expose F95 production receiving admission; old chain branches unchanged."""
from pathlib import Path
p=Path(__file__).resolve().parents[1];old=(p/'c1_s12_medium_chain_v58.py').read_text(encoding='utf-8')
new=old.replace("    repair=cfg.get('scope')=='approved-25m-physical-drainage-repair'", "    production=cfg.get('scope')=='approved-25m-production-profile-repair'\n    repair=production or cfg.get('scope')=='approved-25m-physical-drainage-repair'")
assert new!=old
needle="'approved-25m-physical-drainage-repair') or cfg.get('approved')";assert new.count(needle)==1
new=new.replace(needle,"'approved-25m-physical-drainage-repair','approved-25m-production-profile-repair') or cfg.get('approved')")
needle="command=['l3_plains_stage_v94.py' if repair else";assert new.count(needle)==1
new=new.replace(needle,"command=['l3_plains_stage_v95.py' if production else 'l3_plains_stage_v94.py' if repair else")
target=p/'c1_s12_medium_chain_v59.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
