"""Locate which saved growth stage concentrates runoff into the frame corner."""
import itertools
import json
from pathlib import Path

import numpy as np
from world_model.evidence.va112.audit import drainage
from world_model.evidence.va112.growth_audit import identity
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared


def handoff(z, roots, axis):
    ny, nx = z.shape
    moves = np.array([(dy,dx) for dy,dx in itertools.product((-1,0,1),repeat=2) if dy or dx])
    best = drainage(z).reshape(8,-1)
    choices = best.argmax(axis=0)
    receiver = np.arange(z.size) + moves[choices,0]*nx + moves[choices,1]
    receiver[best.max(axis=0)<=0.] = -1
    cells = np.ones(z.size,np.int64)
    terminals = roots.ravel() | (receiver<0)
    for p in np.argsort(-z.ravel(),kind='stable'):
        if not terminals[p]:
            cells[receiver[p]]+=cells[p]
    assert cells[terminals].sum() == z.size
    cells = cells.reshape(z.shape)
    side = receiver.reshape(ny,nx)[:,-2]
    east_into_contact = (side>=0)&(side%nx==nx-1)
    east_links = (best[2,:].reshape(ny,nx)[:,-2]>0.) | (best[4,:].reshape(ny,nx)[:,-2]>0.) | (best[7,:].reshape(ny,nx)[:,-2]>0.)
    spread = z[:,-2]-z[:,-1]
    highest = int(np.argmax(cells[:,-1]))
    channels = [dict(row_y_m=float(axis[y]), short_crossing_grade_m=float(spread[y]), cells=int(cells[y,-1]))
                for y in np.flatnonzero(cells[:,-1]>=1000)]
    return dict(recipients_over_one_cell=int(np.count_nonzero(cells[:,-1]>1)),
                raw_internal_terminal_cells=int(np.count_nonzero((receiver<0)&~roots.ravel())),
                largest_contact_xy_m=[float(axis[-1]),float(axis[highest])],
                largest_contact_count=int(cells[highest,-1]),
                incoming_d8_east_adjacent_cells=int(east_into_contact.sum()),
                possible_mfd_east_links_from_adjacent_cells=int(east_links.sum()),
                adjacent_cell_height_minus_opposite_contact_m=np.percentile(spread,[0,1,50,99,100]).tolist(),
                major_contact_receivers=channels)


def main(args):
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/tf111/growth_r2/out')
    manifest=base/'TERRAIN.json'
    records=json.loads(manifest.read_bytes())['records']
    assert len(records)==1 and records[0]['family']=='sharp_alpine'
    path=Path(records[0]['file']['path'])
    assert path.parent == base.resolve() and identity(path)==records[0]['file']['sha256']
    with np.load(path) as data:
        stage={key:handoff(data[key],data['roots'],data['axis_m'])
               for key in ('initial_m','pre_erosion_m','pre_material_m','height_m')}
    write(args.out/'HANDOFF.json',dict(source=str(manifest),stages=stage))


if __name__=='__main__':
    dispatch(main)
