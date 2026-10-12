"""Explicit production lake identities; flowing reaches never inherit a lake ID."""
import numpy as np


def migrate(legacy,kind,feature,northern_code,ledger):
    if not all(a.shape==legacy.shape for a in (kind,feature,northern_code)):raise ValueError('Lake identity registration')
    lake=legacy.astype(np.int32,copy=True);body=np.zeros(legacy.shape,np.int32);wet=kind==1
    replaced={r['legacy_lake_id'] for row in ledger['named_lakes'] for r in row['source_legacy_ids']}
    if np.any(np.isin(legacy,list(replaced))&~wet&(kind!=2)):
        raise ValueError('Original replaced lake has unsupported current cells')
    lake[wet|(kind==2)]=0;body[wet]=feature[wet]
    for row in ledger['named_lakes']:
        use=wet&(feature==row['feature_code']);lake[use]=row['reserved_production_lake_id']
    north=wet&(feature==5)&(northern_code>0);body[north]=northern_code[north]
    for row in ledger['intermediate_basin_reservations']:
        use=north&(northern_code==row['basin_code']);lake[use]=row['reserved_production_lake_id']
    return dict(lake_id=lake,water_body_code=body,active=wet|(kind==2))
