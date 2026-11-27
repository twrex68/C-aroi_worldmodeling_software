"""Rebuild the seven withheld native-coast strips after the two-size check passes."""
import argparse
import json
import os
from pathlib import Path
import traceback

from world_model.lp_coast_relief import execute,sources
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent


def build(out):
    probe=load_json(HERE/'probe_r1/out/PROBE.json')
    if not probe['passed'] or {tuple(r['shape']) for r in probe['cases']}!={(121,121),(121,181)}:
        raise ValueError('The two bounded sizes have not passed')
    entries=[]
    data=Path(os.environ['CEAROI_ROOT'])
    for tile,row in sorted(sources().items()):
        dest=out/tile
        initial=execute(data,tile,dest)
        journal=dest/'journal'
        manifest=journal/'commit-000001.json'
        meta=load_json(manifest)
        before=file_identity(manifest)
        blob=journal/meta['blob']['path']
        assert file_identity(blob)=={k:meta['blob'][k] for k in ('bytes','sha256')}
        assert execute(data,tile,dest,resume=True)==initial and file_identity(manifest)==before
        entries.append(dict(id=tile,journal=(journal.relative_to(HERE.parents[3])).as_posix(),
            commit=before,blob=file_identity(blob),source_blob_sha256=row['blob_sha256'],fit=initial['fit']))
    (out/'BUILD.json').write_text(json.dumps(dict(tiles=entries),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'): p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        build(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
