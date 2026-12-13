"""Cross-check the full set of native west, north and south study sites after adjusting their shared banks."""
import argparse,traceback
from pathlib import Path
from world_model.evidence.la33.polish import main
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a,_=ap.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
