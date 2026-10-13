"""Keep approved dry fixed controls dry after native and model edge seeding."""
import numpy as np
import saral_driver_controls_v1 as prior
from saral_driver_controls_v1 import from_fields, select, restore, check_full_sheet

TAG = '|saral-dry-outlets48'


def signature(control):
    value = prior.signature(control)
    return value+TAG if control is not None and (control['fixed'] & ~control['wet']).any() else value


def keep_dry_outlets(outlets, control, rows=None, cols=None):
    if control is None:
        return outlets
    dry = control['fixed'] & ~control['wet']
    if rows is not None:
        dry = dry[rows]
    if cols is not None:
        dry = dry[:, cols]
    if dry.shape != outlets.shape:
        raise ValueError('Dry-control/outlet registration differs')
    return np.asarray(outlets, bool) & ~dry


def prepare_job(job):
    j = prior.prepare_job(job)
    c = job.get('saral_controls')
    if c is None:
        return j
    j['outl'] = keep_dry_outlets(j['outl'], c)
    if j.get('trunk') is not None:
        j['trunk'] = keep_dry_outlets(j['trunk'], c)
    if (c['fixed'] & ~c['wet']).any() and TAG not in j['sig']:
        j['sig'] += TAG
    return j
