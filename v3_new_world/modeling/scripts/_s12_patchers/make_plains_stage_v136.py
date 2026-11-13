"""Bind v135's unchanged local constructor to retained-precision repair v17."""
from pathlib import Path
def main():
    root=Path(__file__).resolve().parents[1]
    old=(root/'l3_plains_stage_v135.py').read_text(encoding='utf-8')
    needle='import l3_drainage_integrity_v16 as integrity';assert old.count(needle)==1
    new=old.replace(needle,'import l3_drainage_integrity_v17 as integrity')
    target=root/'l3_plains_stage_v136.py';assert not target.exists();target.write_bytes(new.encode('utf-8'))
if __name__=='__main__':main()
