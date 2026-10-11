"""Optional current bank/water controls for the actual Stage D driver.

The mask excludes these cells from evolution. Water surfaces are routing base
levels, with beds and water identities retained separately by the source pack.
This interface does not claim floor-aware erosion or hydrologic routing.
"""
import hashlib
import numpy as np

def from_fields(fields, selection):
    if 'saral_design_fixed' not in fields:
        return None
    fixed=np.asarray(fields['saral_design_fixed'][selection],bool)
    wet=np.asarray(fields['carrand_selected_water'][selection],bool)
    bank=np.asarray(fields['saral_fixed_bank'][selection],bool)
    target=np.asarray(fields['z_start'][selection],np.float32)
    if not np.array_equal(fixed,wet|bank) or np.any(wet&bank) or not np.isfinite(target[fixed]).all():
        raise ValueError('Invalid current bank/water controls')
    return dict(fixed=fixed,wet=wet,target=target)

def signature(control):
    if control is None:return ''
    h=hashlib.sha256()
    for k in ('fixed','wet','target'):h.update(np.ascontiguousarray(control[k]).tobytes())
    return '|saral45:'+h.hexdigest()

def select(control,selection):
    return None if control is None else {k:np.ascontiguousarray(v[selection]) for k,v in control.items()}

def prepare_job(job):
    c=job.get('saral_controls')
    if c is None:return job
    if any(v.shape!=job['zs'].shape for v in c.values()):raise ValueError('Misregistered tile controls')
    j=dict(job);j['own']=np.asarray(job['own'],bool)&~c['fixed']
    j['zs']=np.array(job['zs'],copy=True);j['zs'][c['fixed']]=c['target'][c['fixed']]
    j['u']=np.where(j['own'],job['u'],0)
    j['outl']=np.asarray(job['outl'],bool)|c['wet']
    j['trunk']=c['wet'].copy() if job.get('trunk') is None else (np.asarray(job['trunk'],bool)|c['wet'])
    # Standalone bounded jobs must invalidate old checkpoints too.
    if '|saral45:' not in j['sig']:j['sig']+=signature(c)
    return j

def restore(z,control):
    if control is None:return z
    result=np.array(z,copy=True)
    result[control['fixed']]=control['target'][control['fixed']]
    return result

def check_full_sheet(fields,shape):
    if 'native_bbox' not in fields:return
    y0,y1,x0,x1=map(int,fields['native_bbox'])
    if (y0,x0)!=(0,0) or (y1,x1)!=tuple(shape):
        raise ValueError('Registered source core requires bounded tile adapter; full driver assumes origin zero')
