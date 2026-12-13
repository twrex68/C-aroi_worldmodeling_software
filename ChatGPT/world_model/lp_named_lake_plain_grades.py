"""Regional grades of ordinary dry ground surrounding the four named LP lakes."""
from pathlib import Path

import numpy as np

from .contracts import ContractError
from .lp_named_lake_controls import LAKE_IDS
from .lp_production_store import checked_path
from .safe_io import file_identity,load_json

RELEASE='releases/four-named-lake-plain-grades-7b633c81d98e.json'
RELEASE_SHA256='51decf8df88de81140678dd082cb37874390db5cac69708f5983b24543916e37'
POLICY=Path(__file__).parent/'evidence/rg28/EXTERNAL_RETENTION.json'


def window(box, land, store=None):
    """Return finite-area native height targets. Other landforms still control their own relief."""
    top,left,bottom,right=box
    shape=(bottom-top,right-left)
    if land.shape!=shape or land.dtype!=bool:
        raise ContractError('The named-lake plain grades require an aligned native land mask')
    root=Path(store) if store is not None else Path(load_json(POLICY)['destination'])
    rpath=checked_path(root,RELEASE)
    if not rpath.is_file() or file_identity(rpath)['sha256']!=RELEASE_SHA256:
        raise ContractError('The signed named-lake surrounding-plain release is required')
    receipt=load_json(rpath)
    index=receipt['summary']['regional_index']
    if file_identity(checked_path(root,index))!=receipt['files'][index]:
        raise ContractError('Invalid named-lake regional plain index')
    doc=load_json(checked_path(root,index))
    result=np.full(shape,np.nan)
    ids=np.zeros(shape,np.uint8)
    for lake in doc['lakes']:
        name=lake['lake']
        rel=(Path(index).parent/(name+'.npz')).as_posix()
        file=checked_path(root,rel)
        if file_identity(file)!=lake['regional'] or lake['regional']!=receipt['files'][rel]:
            raise ContractError('Invalid surrounding-plain grades for '+name)
        with np.load(file,allow_pickle=False) as src:
            y,x=src['native_yx'].T
            take=(top<=y)&(y<bottom)&(left<=x)&(x<right)
            rows,cols=y[take]-top,x[take]-left
            if not land[rows,cols].all() or ids[rows,cols].any():
                raise ContractError('Named-lake plain grades conflict with the district water or another lake')
            result[rows,cols]=src['regional_height_m'][take]
            ids[rows,cols]=LAKE_IDS[name]
    fields=dict(named_lake_plain_regional_ground_m=result,named_lake_plain_owner=ids)
    return fields,dict(release=RELEASE,sha256=RELEASE_SHA256,index=index,
                       meaning='Native regional height in metres for ordinary shore plain. Individual landform, channel and cargo controls govern their own terrain.')
