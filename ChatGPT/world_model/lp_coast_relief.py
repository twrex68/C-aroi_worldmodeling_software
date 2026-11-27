"""Fit the high ground of the seven independently traced coastal strips to D-113 relief."""
import hashlib
import io
from pathlib import Path

import numpy as np
from cearoi_metric_v1 import KM_PER_DEG

from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError
from .lp_terrain_bindings import checked_sha, MODEL
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity,load_json

ROSTER=MODEL/'evidence/co28/check_r2/out/READY.json'
ROSTER_SHA='78f8c5f9900975810c42ab4a2cb688327a2ccbc5ef9d9a720fe282ed51b92a7d'
SHARE=.94


def sources():
    checked_sha(ROSTER,ROSTER_SHA)
    report=load_json(ROSTER)
    rows=report['outside_class']
    if len(rows)!=7 or any(row['outside']!=['relief_1km_mw_m'] for row in rows):
        raise ContractError('Coastal fit requires the seven source strips failing 1 km relief alone')
    return {row['id']:row for row in rows}


def fit(land,water):
    """Compress the height interval above every fixed margin through one strictly increasing map."""
    wet=np.isfinite(water)
    dry=np.isfinite(land)
    if not np.all(dry^wet) or not np.all(water[wet]==0):
        raise ContractError('Invalid source coastal terrain or sea datum')
    full=np.where(dry,land,water).astype(np.float64)
    edge=np.zeros(full.shape,bool)
    edge[[0,-1],:]=True
    edge[:,[0,-1]]=True
    knee=float(np.max(full[edge]))
    high=full>knee
    result=full.copy()
    result[high]=knee+SHARE*(full[high]-knee)
    if not np.array_equal(result[edge],full[edge]) or not np.array_equal(result[wet],full[wet]):
        raise ContractError('Changed a protected coastal margin')
    return np.where(dry,result,np.nan),dict(upper_height_share=SHARE,knee_height_m=knee,
        changed_land_cells=int(high.sum()),maximum_lowering_m=float(np.max(full-result)))


def execute(root,tile_id,out,resume=False):
    rows=sources()
    if tile_id not in rows:
        raise ContractError('Coastal relief adjustment is outside the verified seven-strip roster')
    row=rows[tile_id]
    declared.require_inside('lp',row['native_bbox'],root=Path(root))
    formula=file_identity(Path(__file__))['sha256']
    sig=hashlib.sha256(canonical_bytes(dict(original=row['commit_sha256'],roster=ROSTER_SHA,code=formula))).hexdigest()
    out=Path(out)
    out.mkdir(exist_ok=True,parents=True)
    with _writer_lock(out/'coast-relief.lock'):
        store=CheckpointStore(out/'journal',sig,max_blob_bytes=2500000,max_entries=1)
        records=store.recover()
        if records:
            if not resume:
                raise ContractError('Coastal fit already exists; resume is required')
            return records[0]['state']
        j=MODEL.parents[1]/row['journal']
        commit=j/'commit-000001.json'
        checked_sha(commit,row['commit_sha256'])
        old=load_json(commit)
        blob=j/old['blob']['path']
        checked_sha(blob,row['blob_sha256'])
        if old['state']['request']['seed']!=row['seed'] or old['blob']['bytes']!=row['blob_bytes']:
            raise ContractError('Source coastline control or geographic seed differs')
        with np.load(blob,allow_pickle=False) as f:
            fields={k:f[k] for k in f.files}
        fields['land_height_m'],stats=fit(fields['land_height_m'],fields['water_surface_m'])
        z=fields['land_height_m']
        state=dict(old['state'],schema='lp-reviewed-coast-relief-v1',source_commit_sha256=row['commit_sha256'],
                   source_terrain_sha256=row['blob_sha256'],fit_code_sha256=formula,fit=stats,
                   minimum_land_m=float(np.nanmin(z)),maximum_land_m=float(np.nanmax(z)),
                   source_maximum_terrain_lift_m=old['state']['maximum_terrain_lift_m'],
                   shape_acceptance='awaits independent registered-range readback')
        width=z.shape[1]
        pitch=1000*old['state']['frame']['dlon_deg']*np.cos(np.radians(fields['latitude']))
        baseline=np.maximum(0.,(np.arange(width-1,-1,-1)-.5)[None,:])*(pitch*KM_PER_DEG)[:,None]*.00006
        state['maximum_terrain_lift_m']=float(np.nanmax(z-baseline))
        with io.BytesIO() as buf:
            np.savez_compressed(buf,**fields)
            store.commit(buf.getvalue(),state)
        return state
