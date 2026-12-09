"""Dispatch bounded native river-tile controls to their district and marine writers."""
import hashlib
import io
from pathlib import Path

import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_native_geom_v1 import NativeTransform

from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .harness.replay_release import digest, read, require
from .lake_divergence import steepest_receivers
from .obligations import declared
from .saved_tile_controls import JOURNALS, read_bound_tiles


class CellMismatch(ValueError):
    def __init__(self, case, field, yx, detail):
        self.record = dict(case=case, field=field, native_yx=list(map(int,yx)), detail=str(detail))
        super().__init__(str(self.record))


def first_error(bad, origin, case, field, detail):
    points = np.argwhere(bad)
    if len(points):
        raise CellMismatch(case, field, points[0]+origin, detail)


class SavedDistrictDispatch:
    """Each work item writes one district's exclusive cells on one tile. Marine uses ID zero."""

    def __init__(self, root, case, district_catalog, district_blocks, bundle_sha):
        self.case = case['folder']
        box = case['bbox']
        declared.require_inside('lp',box,root=root)
        views = list(read_bound_tiles(root,self.case))
        journal = JOURNALS/self.case/'journal/commit-000001.json'
        require(digest(journal) == case['commit_sha256'], 'Input journal changed')
        state = read(journal)['state']
        basin = state['request']['basin']
        control = state['sources']['transform']
        require(digest(root/control['path']) == control['sha256'], 'Native transform changed')
        self.transform = NativeTransform.from_json(root/control['path'])
        self.origin = np.array(box[:2])
        self.names = {i:row['district_instance_id'] for i,row in enumerate(district_catalog['instances'],1)}
        self.names[0] = 'marine'
        shape = (box[2]-box[0],box[3]-box[1])
        self.owners = np.full(shape,-1,np.int32)
        shared = np.full(shape,np.nan,np.float64)
        self.views = {}
        self.tasks = []
        read_districts = set()
        for view in views:
            tile = view['tile']['tile_id']
            a,b,c,d = view['bbox']
            y,x,Y,X = view['tile']['local_read_bbox']
            window = np.s_[y:Y,x:X]
            core, halo, z = view['core'],view['halo'],view['heights']
            local = self.owners[window]
            first_error(core & (local >= 0),[a,b],self.case,'owner','second tile claims the same cell')
            local[core] = tile
            common = shared[window]
            first_error(halo & np.isfinite(common) & (common != z),[a,b],self.case,'shared height','tile reads disagree')
            common[halo] = z[halo]
            size = district_catalog['block_px']
            district = district_blocks[np.arange(a,c)[:,None]//size,np.arange(b,d)[None,:]//size].astype(np.int32)
            read_districts.update(self.names[int(i)] for i in np.unique(district) if i > 0)
            shore = view['fields'][basin+'_shore']
            first_error(core & ~shore & ~np.isin(district,[k for k,v in self.names.items()
                        if v in case['district_blocks_in_tile_read_boxes']]),[a,b],self.case,'district','no admitted land writer')
            first_error(core & ~view['fields'][basin+'_candidate'],[a,b],self.case,'owner','outside bound strip')
            district[shore] = 0
            self.views[tile] = (view,district)
            self.tasks.extend((tile,int(i)) for i in np.unique(district[core]))
        first_error(np.isfinite(shared) != (self.owners >= 0),self.origin,self.case,'owner','read cell lacks a writer')
        self.read_districts = sorted(read_districts)
        self.signature = hashlib.sha256(canonical_bytes(dict(journal=case['commit_sha256'], bundle=bundle_sha,
            district_input=case['district_inputs'], code=digest(Path(__file__)), tasks=self.tasks))).hexdigest()

    def batch(self, tile, district):
        view, codes = self.views[tile]
        z = view['heights']
        box = view['bbox']
        core = view['core'] & (codes == district)
        def distance(first, second):
            return 1000.*gc_km(*self.transform.latlon(*first.T),*self.transform.latlon(*second.T))
        receivers = steepest_receivers(z,box,distance)
        y,x = np.nonzero(core)
        ry,rx = np.unravel_index(receivers[y,x],z.shape)
        stopped = (ry == y) & (rx == x)
        bad = (stopped != (district == 0)) | (~np.isfinite(z[ry,rx])) | ((district == 0) & (z[y,x] != 0))
        if bad.any():
            i = np.flatnonzero(bad)[0]
            raise CellMismatch(self.case,'receiver',[y[i]+box[0],x[i]+box[1]],'unexpected sink, terminal stage or missing receiver')
        native = np.column_stack((y,x))+box[:2]
        dest = np.column_stack((ry,rx))+box[:2]
        dest_tiles = self.owners[tuple((dest-self.origin).T)]
        halo_yx = np.argwhere(view['halo'])
        raw = io.BytesIO()
        np.savez_compressed(raw, yx=native, height=z[y,x], receiver_yx=dest, receiver_height=z[ry,rx],
                            receiver_tile=dest_tiles, receiver_district=codes[ry,rx],
                            halo_yx=halo_yx+box[:2], halo_height=z[tuple(halo_yx.T)])
        return raw.getvalue()

    def execute(self, journal, *, reverse=False, partial=False, resume=False):
        order = list(reversed(self.tasks)) if reverse else self.tasks
        store = CheckpointStore(journal,self.signature,max_entries=len(order),max_blob_bytes=250000)
        prefix = store.recover()
        reused = [(r['state']['tile'],r['state']['district']) for r in prefix]
        require(reused == order[:len(reused)] and
                (0 < len(prefix) < len(order) if resume else not prefix), 'Unexpected persisted dispatch prefix')
        end = len(order)//2 if partial else len(order)
        built = []
        for tile,district in order[len(prefix):end]:
            payload = self.batch(tile,district)
            store.commit(payload,dict(case=self.case,tile=tile,district=district,writer=self.names[district]))
            built.append((tile,district))
        return dict(reused=reused,built=built,expected=len(order),read_districts=self.read_districts,
                    signature=self.signature,complete=end == len(order))
