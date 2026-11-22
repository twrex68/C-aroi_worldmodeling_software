"""Exercise the R42 shelf and basin consumers on an open and shoaled analytic throat."""
from pathlib import Path
import numpy as np
from source_map import ROOT, read, save, output, tiles
from world_model.marine_connectivity import ordered_water_path
import cearoi_passages_v1 as passages


def run(out):
    reg = ROOT/'v3_new_world/modeling/intermediates/rf1/l2_marine_registry_v2.json'
    assert tiles.sha256(reg)=='3bf4daef55eb1800c7389ef885925e470bf604ce6068d41e6747b12f1937f028'
    contract = next(v['contract'] for v in read(reg)['passage_contracts'] if v['id']=='PASS-MINITH')
    threshold = contract['passable_depth_threshold_m']
    width = contract['passable_width_km']
    length = contract['throat_section_km']
    sill = -contract['throat_floor_m']
    expected = passages.contract_area_m2(dict(passable_width_km=width,sill_depth_m=sill))
    rows={}
    for metres in (250,1000):
        pitch = metres/1000
        w = round(length/pitch)
        channel = round(width/pitch)
        h = channel+2*round(10/pitch)
        mid = w//2
        throat = np.abs(np.arange(h)+.5-h/2) < channel/2
        bed = np.full((h,w+2),-float(np.mean(contract['shoulders_depth_m'])))
        bed[throat,:] = -sill
        labels = np.full(bed.shape,2,np.uint8)
        labels[:,0],labels[:,-1] = 1,3
        start,end = (h//2,0),(h//2,w+1)
        cases={}
        for case in ('open','shoaled'):
            candidate = bed.copy()
            if case=='shoaled':
                candidate[:,mid] = -threshold+1
            admissible = np.isfinite(candidate) & (-candidate>=threshold)
            path = ordered_water_path(np.where(admissible,labels,0),start,end)
            assert (path is not None)==(case=='open')
            area = float((-candidate[admissible[:,mid],mid]*metres).sum())
            assert area==(expected if case=='open' else 0)
            np.savez_compressed(out/f'{metres}_{case}.npz',bed_m=candidate,regions=labels)
            cases[case]=dict(steps=len(path)-1 if path else None,passable_width_km=float(admissible[:,mid].sum()*pitch),
                             effective_area_m2=area)
        rows[metres]=cases
    save(out/'FIXTURES.json',dict(contract=contract,fixtures=rows,constructed_real_terrain=False))

if __name__=='__main__':
    run(output())
