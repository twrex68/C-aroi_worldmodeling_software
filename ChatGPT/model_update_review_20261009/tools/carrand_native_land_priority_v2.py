"""Exact native priority from complete approved Saral control packs."""
import numpy as np
from carrand_native_land_priority_v1 import NativeLandPriority as PriorPriority


class NativeLandPriority(PriorPriority):
    def __init__(self, bank, valley):
        a = {}
        for name, pack, key in (('bank', bank, 'bank_target_m'), ('valley', valley, 'target_m')):
            yx = pack['native_yx']
            index = yx[:, 0].astype(np.int64)*8192+yx[:, 1]
            assert len(np.unique(index)) == len(index) and np.isfinite(pack[key]).all()
            a['approved_'+name+'_native_index'] = index
            a['approved_'+name+'_'+key] = pack[key]
        a.update(native_index=a['approved_bank_native_index'], bank_core=bank['bank_core'],
                 bank_contributors=bank['bank_contributors'])
        super().__init__(a)
