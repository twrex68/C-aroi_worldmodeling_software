"""Bind the authored crossing to each existing pilot tile without regenerating terrain."""
import sys
from pathlib import Path
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

D=Path(__file__).resolve().parent
KS=D.parent/'ks21'
sys.path.insert(0,str(D.parent/'nj21'))
from join import ROOT,inventoried,output,read,save


def main(out):
    rule=read(D/'CROSSING.json')
    digest=tiles.sha256(D/'CROSSING.json')
    before=inventoried(KS,'control_r1/out/CONTROL_TILES.json')
    records=[]
    for rec in before['records']:
        src=KS/'control_r1/out'/rec['file']
        assert tiles.sha256(src)==rec['file_sha256']
        f,m=tiles.read_tile(src)
        assert m['origin_yx']==rule['corner_yx'] and m['stage_m']==rule['stage_m']
        assert np.array_equal(f['route_yx'][-2:],[rule['donor_yx'],rule['receiver_yx']])
        m['authored_crossing']=dict(decision=rule['decision'],rule_sha256=digest,
            origin_native_yx=rule['corner_yx'],source_tile_sha256=rec['file_sha256'],
            location='landward face of the first ocean row, centreline of the outlet column')
        records.append(tiles.write_tile(out,rec['tile_id'],f,m,sorted(f)))
    save(out/'BOUND.json',dict(rule_sha256=digest,records=records))

if __name__=='__main__':
    main(output())
