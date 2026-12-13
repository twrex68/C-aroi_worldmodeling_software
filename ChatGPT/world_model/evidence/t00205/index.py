"""Reopen the native indexes and resolve the district writer for each saved finite cell."""
import argparse
from pathlib import Path

import numpy as np
from world_model.harness import tile_release as scope
from world_model.harness.replay_release import read, digest, require
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import write_new_json
from world_model.trunk_tiles import read_trunk_tile


def run(root, out):
    index = read(scope.DIRECTORY/'INDEX.json')
    for case in index['cases']:
        declared.require_inside('lp', case['bbox'], root=root)
    districts, blocks = Registry(str(root)).districts()
    bp = districts['block_px']
    results = []
    for case in index['cases']:
        journal = scope.REPORT.parent/'build_r1/out'/case['folder']/'journal'
        commit = journal/'commit-000001.json'
        require(digest(commit) == case['commit_sha256'], 'Changed saved tile index')
        record = read(commit)
        blob = journal/record['blob']['path']
        require(digest(blob) == case['blob_sha256'] == record['blob']['sha256'], 'Changed saved payload')
        a, b, c, d = case['bbox']
        district = blocks[np.arange(a, c)[:, None] // bp, np.arange(b, d)[None, :] // bp]
        with np.load(blob, allow_pickle=False) as src:
            z, owners, water = src['drainage_elevation_m'], src['tile_owner'], src['receiving_water']
        writers = np.zeros(z.shape, np.int16)
        for tile in record['state']['trunk_tiles']:
            y, x, Y, X = tile['local_read_bbox']
            core, halo, local = read_trunk_tile(owners, z, tile)
            writers[y:Y, x:X] += core
            require(np.isfinite(local[halo]).all(), 'Nonfinite data in saved tile halo')
        mismatch = (writers != np.isfinite(z)) | (np.isfinite(z) & ~water & (district <= 0))
        if mismatch.any():
            y, x = map(int, np.argwhere(mismatch)[0])
            write_new_json(out/'MISMATCH.json', dict(folder=case['folder'], field='writer',
                native_yx=[y+a, x+b], tile=int(owners[y,x]), writers=int(writers[y,x]),
                district_index=int(district[y,x]), water=bool(water[y,x])))
            raise ValueError('First unmatched writer; see MISMATCH.json')
        ids, counts = np.unique(district[np.isfinite(z) & ~water], return_counts=True)
        results.append(dict(folder=case['folder'], district_cells={
            districts['instances'][int(i)-1]['district_instance_id']:int(n) for i,n in zip(ids,counts)}))
    write_new_json(out/'RESULT.json', dict(passed=True, cases=results))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ('root','work','out'):
        p.add_argument('--'+name, required=True, type=Path)
    args = p.parse_args()
    run(args.root,args.out)