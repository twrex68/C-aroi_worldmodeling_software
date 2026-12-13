"""Build one owned portion of the disjoint coastal terrain inventory."""
import argparse
import json
import os
from pathlib import Path
import traceback

from world_model.lp_reviewed_coast import ReviewedCoasts
from world_model.lp_coastal_ground import CoastalGround
from world_model.safe_io import file_identity, load_json

BATCH_SIZE = 32

def main(out):
    root = Path(os.environ['CEAROI_ROOT'])
    run = int(out.parent.name.split('_r')[1])
    model = CoastalGround(root) if run==9 else ReviewedCoasts(root)
    # Batch 1 is retained as an engineering control. Its producer used one
    # local texture seed at different sites. Rebuild those 32 once as batch 8.
    part = 1 if run == 8 else run
    tiles = list(model.tiles.values())[(part-1)*BATCH_SIZE:part*BATCH_SIZE]
    if run==9:
        tiles=[]
        for prior in range(2,9):
            old=load_json(out.parent.parent/f'build_r{prior}/out/BUILD.json')
            for failure in old['failed']:
                if 'Metric cardinal spacing must be positive and at most 50 m' in failure['traceback']:
                    tiles.append(model.tiles[failure['id']])
    if not tiles:
        raise ValueError('No islands of eligible plain in this batch')
    result = dict(batch=run,planned=len(tiles),built=[],failed=[])
    out.mkdir(parents=True,exist_ok=True)
    for tile in tiles:
        key = tile['id']
        try:
            dest = out/key
            state = model.execute(key,dest)
            commit = dest/'journal/commit-000001.json'
            manifest = load_json(commit)
            before = file_identity(commit)['sha256']
            ident = file_identity(dest/'journal'/manifest['blob']['path'])['sha256']
            if state!=model.execute(key,dest,resume=True) or before!=file_identity(commit)['sha256'] or ident!=manifest['blob']['sha256']:
                raise ValueError('Resume state, committed manifest or original blob differs')
            result['built'].append(dict(id=key,journal=dest.joinpath('journal').relative_to(Path(__file__).resolve().parents[4]).as_posix(),
                                        commit_sha256=before,blob_sha256=ident,exact_resume=True))
        except Exception:
            result['failed'].append(dict(id=key,traceback=traceback.format_exc()))
        (out/'BUILD.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    try:
        main(a.out)
    except Exception:
        a.out.mkdir(parents=True,exist_ok=True)
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
