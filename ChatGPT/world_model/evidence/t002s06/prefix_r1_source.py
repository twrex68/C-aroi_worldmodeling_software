"""Run the bounded dispatch, deliberately yielding a nonempty journal for each restart."""
import argparse
import os
import shutil
from pathlib import Path

from world_model.harness.tile_dispatch_release import BUNDLE, D
from world_model.harness.replay_release import digest, read, require
from world_model.harness.tile_repair_release import PRIOR
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import write_new_json
from world_model.saved_tile_dispatch import SavedDistrictDispatch, CellMismatch


def run(root,out):
    job = out.parent.name
    bundle = read(BUNDLE)
    for case in bundle['cases']:
        declared.require_inside('lp',case['bbox'],root=root)
    require(declared.record()['saved_bundle_sha256'] == digest(BUNDLE),'Saved input gate required')
    sources = read(PRIOR/'INDEX.json')['district_inputs']
    require(all(digest(root/v['path']) == v['sha256'] for v in sources.values()), 'District inputs changed')
    catalog,blocks = Registry(str(root)).districts()
    runs = {}
    for case in bundle['cases']:
        folder = case['folder']
        dispatch = SavedDistrictDispatch(root,dict(case,district_inputs=sources),catalog,blocks,digest(BUNDLE))
        runs[folder] = {}
        for mode in (['forward','reverse'] if job == 'clean_r1' else ['restart']):
            journal = out/folder/mode
            if job == 'resume_r1':
                # The earlier owner's output is immutable. Recover its published bytes in this owner's journal.
                shutil.copytree(D/'prefix_r1/out'/folder/mode,journal)
            runs[folder][mode] = dispatch.execute(journal,reverse=mode == 'reverse',
                partial=job == 'prefix_r1',resume=job == 'resume_r1')
    write_new_json(out/'DISPATCH.json',dict(job=job,pid=os.getpid(),cases=runs))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('root','work','out'):
        parser.add_argument('--'+name,type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args.root,args.out)
    except CellMismatch as exc:
        write_new_json(args.out/'MISMATCH.json',exc.record)
        raise
