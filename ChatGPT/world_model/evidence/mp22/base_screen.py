"""Screen source-map water witnesses against the three intersecting base partitions."""
from pathlib import Path
import numpy as np
import cearoi_metric_v1 as planet
import cearoi_s12_sheet_geom_v3 as geom

from crossings import interfaces
from source_map import D,ROOT,read,save,output,tiles,ordered_water_path

SLUGS = ('lp','arisca_ulthwain','farhold_group')


def run(out):
    manifest_path = ROOT/'v3_new_world/modeling/intermediates/rf1/world_master_20261001_b1_v1/stitch_input_manifest.json'
    assert tiles.sha256(manifest_path)=='fe7c7220f26f204af0c15d43f616a700fe92c14777ff89189d348e01a3b8866d'
    manifest = read(manifest_path)
    witnesses = read(D/'map_r3/out/WITNESSES.json')
    cases = list(interfaces())
    ox,oy = cases[0][4]
    # Limit this test to the envelope of the two witnessed routes plus a
    # 32 source-pixel search margin. No geometry or bed is generated.
    points = np.vstack([v['path_yx'] for v in witnesses['results'].values()])
    y0,x0 = np.maximum(points.min(axis=0)-32,0)
    y1,x1 = np.minimum(points.max(axis=0)+33,cases[0][1].shape)
    shape = (int(y1-y0),int(x1-x0))
    cover = np.zeros(shape,np.uint8)
    nonocean = np.zeros_like(cover)
    yy,xx = np.indices(shape)
    lat = planet.WORLD_LAT_MAX-(oy+y0+yy+.5)*2*planet.WORLD_LAT_MAX/3848
    lon = (ox+x0+xx+.5)*360/8192
    for i,slug in enumerate(SLUGS):
        row = next(r for r in manifest['sources'] if r['slug']==slug)
        for key in ('partition','transform'):
            assert tiles.sha256(Path(row[key]['path']))==row[key]['sha256']
        g = geom.sheet_geom(slug)
        y,x = g.inverse(lat,lon)
        iy,ix = np.floor(y+.5).astype(int),np.floor(x+.5).astype(int)
        with np.load(row['partition']['path']) as pack:
            cls = pack['cls']
            assert cls.shape==g.frame_shape
            hit = (iy>=0)&(iy<cls.shape[0])&(ix>=0)&(ix<cls.shape[1])
            cover[hit] |= 1<<i
            nonocean[hit] |= (cls[iy[hit],ix[hit]]!=0).astype(np.uint8)<<i
    eligible = (cover!=0)&(nonocean==0)
    results = {}
    for sea,roles,start,anchor,origin,cut,approach in cases:
        original = np.array(witnesses['results'][sea]['path_yx'])-[y0,x0]
        idx = tuple(original.T)
        gated = np.where(eligible,roles[y0:y1,x0:x1],0)
        terminal = tuple(np.array(start)-[y0,x0])
        throat = tuple(np.array(anchor)-[y0,x0])
        path = ordered_water_path(gated,terminal,throat)
        world_xy = [[int(x+ox+x0),int(y+oy+y0)] for y,x in path] if path is not None else None
        results[sea] = dict(original_steps=len(original)-1,uncovered_original=int((cover[idx]==0).sum()),
            disputed_original=int(((nonocean[idx]!=0)&(nonocean[idx]!=cover[idx])).sum()),
            original_with_nonocean=int((nonocean[idx]!=0).sum()),
            source_terminal_coverage_bits=int(cover[terminal]),source_terminal_nonocean_bits=int(nonocean[terminal]),
            source_anchor_coverage_bits=int(cover[throat]),source_anchor_nonocean_bits=int(nonocean[throat]),
            base_screened_path_world_xy=world_xy,base_screened_steps=len(path)-1 if path else None)
    np.savez_compressed(out/'BASE.npz',cover=cover,nonocean=nonocean,origin_xy=[ox+x0,oy+y0])
    save(out/'BASE.json',dict(slugs=SLUGS,results=results,box_xyxy=[int(ox+x0),int(oy+y0),int(ox+x1),int(oy+y1)],
            semantics='Source-pixel centers inside at least one listed frame, class 0 in every covering frame.'))
if __name__=='__main__':
    run(output())
