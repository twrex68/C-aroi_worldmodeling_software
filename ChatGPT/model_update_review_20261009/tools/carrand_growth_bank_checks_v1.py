"""Explicit fixed-bank invariants on preserved full-size growth states."""
import numpy as np
from launch_carrand_scoped_worker_v5 import bound


def load_bank_mask(control):
    with np.load(bound(control['start_payload']), allow_pickle=False) as p:
        mask=np.unpackbits(p['packed_inner_banks'],axis=1,count=control['model_shape'][1],bitorder='little').astype(bool)
        assert int(mask.sum())==control['model_inner_bank_cells']
    return mask


def fixed_bank_checks(current,start,own,outlets,bank):
    return dict(fixed_bank_registration=current.shape==start.shape==own.shape==outlets.shape==bank.shape,
        fixed_banks_not_owned=not bool(own[bank].any()),
        fixed_banks_not_drainage_outlets=not bool(outlets[bank].any()),
        fixed_bank_heights_exact=np.array_equal(current[bank],start[bank]))
