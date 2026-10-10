"""Explicit Carrand source-boundary operations; no inherited raster is edited.

The optional support pack is native registered. Heights are absolute metres;
feature relief, depths, uplift rates and dimensionless fields are kept separate.
This interface is not a terrain solver or authority to run the inherited chain.
"""
import json
from pathlib import Path
import hashlib
import numpy as np


def _identity(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        while raw:=stream.read(1048576):h.update(raw)
    return h.hexdigest()


def load_pack(manifest,shape,origin=(0,0)):
    path=Path(manifest);meta=json.loads(path.read_text(encoding='utf-8'))
    if meta['schema']!='carrand-source-window-pack-v1' or meta['shape']!=list(shape) or meta['origin_yx']!=list(origin):
        raise ValueError('Source support registration mismatch')
    payload=(path.parent/meta['payload']['path']).resolve()
    if payload.parent!=path.parent.resolve() or _identity(payload)!=meta['payload']['sha256']:
        raise ValueError('Source support payload identity mismatch')
    with np.load(payload,allow_pickle=False) as a:pack={k:a[k] for k in a.files}
    pack['binding']=meta['binding'];return pack


def rebase_stage_c(fields,reference,cls,support=None):
    """Apply the new datum before D; move all absolute feature targets together.

    The source layer separates feature relief even on class-12 cells. Its
    regional datum is not permission to replace a feature with plain height.
    """
    if support is None:return fields,{}
    shape=reference.shape
    for key in ('target_base_m','baseline_base_m','eligible_land','water_surface_m','selected_water'):
        if support[key].shape!=shape:raise ValueError('Support shape '+key)
    allowed=support['eligible_land'];water=support['selected_water']
    if allowed.dtype!=bool or water.dtype!=bool or np.any(allowed&water):raise ValueError('Exclusive masks required')
    if np.any(allowed&np.isin(cls,(0,1,2,3))) or not np.isfinite(reference).all():raise ValueError('Land mask/source')
    target=support['target_base_m'];oldbase=support['baseline_base_m']
    if not np.isfinite(target[allowed]).all() or not np.isfinite(oldbase[allowed]).all() or np.any(target[allowed]<500):raise ValueError('Land datum/floor')
    out={k:v.copy() for k,v in fields.items()}
    feature=np.isin(cls,(4,5,6))|(fields['upl_type']>0)|fields['lem_extra']
    # Protected authored nonplain ground is also carried as relief, not flattened.
    plain=allowed&(cls==12)&~feature&~fields['protect']
    carried=allowed&~plain
    shift=np.zeros(shape,np.float64)
    shift[carried]=np.maximum(target[carried]-oldbase[carried],0)
    # R135: cap the realised base and summit rise together, never squash headroom.
    absolute=['z_start','ceiling']
    high=np.maximum(fields['z_start'].astype(float),reference.astype(float))
    finite=np.isfinite(fields['ceiling']);high[finite]=np.maximum(high[finite],fields['ceiling'][finite])
    for name,domain in (('upl_mean',fields['upl_type']>0),('upl_peak',fields['upl_type']>0),('lone_target',fields['lone_target']>0)):
        high[domain]=np.maximum(high[domain],fields[name][domain])
    shift[carried]=np.minimum(shift[carried],np.maximum(8424-high[carried],0))
    for name in absolute:
        m=carried&np.isfinite(out[name]);out[name][m]=(out[name][m].astype(float)+shift[m]).astype(out[name].dtype)
    for name,domain in (('upl_mean',fields['upl_type']>0),('upl_peak',fields['upl_type']>0),('lone_target',fields['lone_target']>0),('canyon_base',fields['canyon_h']>0)):
        m=carried&domain;out[name][m]=(out[name][m].astype(float)+shift[m]).astype(out[name].dtype)
    out['z_start'][plain]=target[plain]
    source_reference=reference.copy();source_reference[carried]=(reference[carried].astype(float)+shift[carried]).astype(reference.dtype)
    source_reference[plain]=target[plain]
    if not np.isfinite(support['water_surface_m'][water]).all():raise ValueError('Selected water datum')
    out['z_start'][water]=support['water_surface_m'][water];source_reference[water]=support['water_surface_m'][water]
    # Marker arrays travel in the field, so consumers cannot silently reload the
    # original reference. Relative depths and process parameters are untouched.
    out.update(carrand_reference_m=source_reference,carrand_plain_datum_m=target.astype(np.float32),
        carrand_plain_active=plain,carrand_feature_shift_m=shift.astype(np.float32),
        carrand_selected_water=water.copy(),carrand_support_active=allowed|water)
    summary=dict(schema='carrand-source-carry-v1',binding=support['binding'],plain_cells=int(plain.sum()),
        feature_cells=int(carried.sum()),selected_water_cells=int(water.sum()),
        feature_rise_range_m=[float(shift[carried].min()),float(shift[carried].max())] if carried.any() else None,
        global_plain_mean_revalidated=False,terrain_complete=False)
    return out,summary


def reference_from_field(field,window,fallback):
    return field['carrand_reference_m'][window].astype(fallback.dtype) if 'carrand_reference_m' in field else fallback


def plain_base_from_field(field,window,fallback):
    if 'carrand_plain_active' not in field:return fallback
    out=fallback.copy();mask=field['carrand_plain_active'][window]
    out[mask]=field['carrand_plain_datum_m'][window][mask]
    return out


def feature_shift_from_field(field,window):
    return field['carrand_feature_shift_m'][window] if 'carrand_feature_shift_m' in field else None


def island_pre_target(peak,fraction,shift=None):
    # A fixed fraction of an absolute peak attenuates a new datum. Apply the
    # fraction to the original height, then carry the full datum increment.
    if shift is None:return fraction*peak
    return fraction*(peak-shift)+shift


def feather_comparison_reference(field,window,old_pre,old_reference):
    if 'carrand_reference_m' not in field:return old_pre
    return old_pre.astype(float)+(field['carrand_reference_m'][window].astype(float)-old_reference.astype(float))
