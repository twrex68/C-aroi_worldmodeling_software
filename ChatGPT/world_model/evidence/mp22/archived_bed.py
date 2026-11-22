"""Intersect the verified island walks with the retained R42 Minith proof at its original scale."""
from pathlib import Path
import numpy as np
from source_map import ROOT, D, ANCHOR, read, save, output, tiles


def run(out):
    rel=Path('marine_proofs_20260921_v1/p1_minith_v2')
    folder=ROOT/'v3_new_world/modeling/intermediates/rf1'/rel
    if not folder.is_dir():
        folder=Path('F:/Cearoi_archive/rf1_cold')/rel
    path, report=folder/'p1_minith_v2.npz',folder/'report.json'
    assert tiles.sha256(path)=='218761a64126cef1791c97b925b1bb6d7acf41e9ab2949b3aa165a12424932e8'
    assert tiles.sha256(report)=='751f1b8d96848e9e31a3cbfbe934ee99586378891550c185161e7263156158d6'
    with np.load(path) as z:
        wet,bed,thalweg=z['wet'],z['z_bed'],z['thalweg_yx']
    assert bed.shape==wet.shape==(650,700)
    origin=np.array([1050,1850])
    anchor_yx=tuple((ANCHOR-origin)[::-1])
    station=thalweg[np.linalg.norm(thalweg-anchor_yx,axis=1).argmin()]
    gates=read(report)['gates']
    assert round(float(bed[tuple(station)]),1)==gates['throat_floor_m']
    results={}
    for sea,row in read(D/'map_r5/out/NATIVE_EDGES.json')['results'].items():
        xy=np.array(row['route_world_xy'])-origin
        x,y=xy.T
        inside=(y>=0)&(y<bed.shape[0])&(x>=0)&(x<bed.shape[1])
        depths=-bed[y[inside],x[inside]]
        supported=wet[y[inside],x[inside]]
        n=int(supported.sum())
        allowable=supported & (depths>=20)
        terminal_suffix=0
        for ok in allowable[::-1]:
            if not ok:
                break
            terminal_suffix+=1
        end=int(np.flatnonzero(inside)[-1])
        assert end==len(x)-1 and np.all(inside[np.flatnonzero(inside)[0]:])
        results[sea]=dict(route_vertices=len(x),outside=int((~inside).sum()),inside=int(inside.sum()),
            wet=n,dry=int((~supported).sum()),at_least_20_m=int(allowable.sum()),
            below_threshold_wet=n-int(allowable.sum()),contiguous_passable_vertices_to_anchor=terminal_suffix,
            passable_suffix_start_xy=(xy[end-terminal_suffix+1]+origin).tolist() if terminal_suffix else None)
    save(out/'BED.json',dict(results=results,anchor_m=float(bed[anchor_yx]),sill_m=float(bed[tuple(station)]),
        sill_xy=(station[::-1]+origin).tolist(),archived_width_km=gates['passable_width_at_sill_km'],
        archived_width_quantization_km=gates['quantization_km'],archive=str(path),sha256=tiles.sha256(path),
        production_width_km=60, production_bed_verified=False))


if __name__=='__main__':
    run(output())
