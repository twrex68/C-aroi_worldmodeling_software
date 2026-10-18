"""Optional registered source-boundary carry; no inherited raster is edited.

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


def load_pack(manifest,shape,origin=None):
    path=Path(manifest);meta=json.loads(path.read_text(encoding='utf-8'))
    h,w=meta['shape'];y,x=meta['origin_yx']
    if (meta['schema']!='terrain-source-window-pack-v1' or h<1 or w<1 or y<0 or x<0
            or y+h>shape[0] or x+w>shape[1] or (origin is not None and [y,x]!=list(origin))):
        raise ValueError('Source support registration mismatch')
    payload=(path.parent/meta['payload']['path']).resolve()
    if payload.parent!=path.parent.resolve() or _identity(payload)!=meta['payload']['sha256']:
        raise ValueError('Source support payload identity mismatch')
    with np.load(payload,allow_pickle=False) as a:pack={k:a[k] for k in a.files}
    pack['binding']=meta['binding']
    pack['land_floor_m']=meta['land_floor_m']
    pack['height_cap_m']=meta['height_cap_m']
    pack['origin_yx']=(y,x)
    return pack


def rebase_stage_c(fields,reference,cls,support=None):
    """Apply the new datum before D; move all absolute feature targets together.

    The source layer separates feature relief even on class-12 cells. Its
    regional datum is not permission to replace a feature with plain height.
    """
    if support is None:return fields,{}
    local_shape=support['eligible_land'].shape
    if local_shape!=reference.shape:
        y,x=support['origin_yx'];h,w=local_shape
        if y<0 or x<0 or y+h>reference.shape[0] or x+w>reference.shape[1]:
            raise ValueError('Source window outside field')
        win=(slice(y,y+h),slice(x,x+w))
        if 'source_support_active' in fields and np.any(fields['source_support_active'][win]&
                                                         (support['eligible_land']|support['selected_water'])):
            raise ValueError('Overlapping source windows')
        local={key:value[win] for key,value in fields.items() if isinstance(value,np.ndarray) and value.shape==reference.shape}
        patch,report=_rebase_local(local,reference[win],cls[win],support)
        out=fields.copy()
        marker_keys=('source_reference_m','source_plain_datum_m','source_plain_active',
                     'source_feature_shift_m','source_selected_water','source_support_active',
                     'source_minimum_land_height_m')
        for key,value in patch.items():
            if key in marker_keys:
                if key in fields:whole=fields[key].copy()
                elif key=='source_reference_m':whole=reference.copy()
                elif key=='source_minimum_land_height_m':whole=np.full(reference.shape,-np.inf,dtype=value.dtype)
                else:whole=np.zeros(reference.shape,dtype=value.dtype)
                whole[win]=value;out[key]=whole
            elif not np.array_equal(value,fields[key][win]):
                whole=fields[key].copy();whole[win]=value;out[key]=whole
        report['origin_yx']=[y,x]
        return out,report
    return _rebase_local(fields,reference,cls,support)


def _rebase_local(fields,reference,cls,support):
    shape=reference.shape
    for key in ('target_base_m','baseline_base_m','eligible_land','water_surface_m','selected_water'):
        if support[key].shape!=shape:raise ValueError('Support shape '+key)
    allowed=support['eligible_land'];water=support['selected_water']
    if allowed.dtype!=bool or water.dtype!=bool or np.any(allowed&water):raise ValueError('Exclusive masks required')
    if np.any(allowed&np.isin(cls,(0,1,2,3))) or not np.isfinite(reference).all():raise ValueError('Land mask/source')
    target=support['target_base_m'];oldbase=support['baseline_base_m']
    floor=float(support['land_floor_m'])
    cap=float(support['height_cap_m'])
    if not np.isfinite([floor,cap]).all() or cap <= floor:raise ValueError('Land floor/height cap')
    if not np.isfinite(target[allowed]).all() or not np.isfinite(oldbase[allowed]).all() or np.any(target[allowed]<floor):raise ValueError('Land datum/floor')
    out={k:v.copy() for k,v in fields.items()}
    feature=np.isin(cls,(4,5,6))|(fields['upl_type']>0)|fields['lem_extra']
    # Protection flags remain held, but authored plain datum changes also apply
    # to protected class-12 ground. Actual feature ownership takes precedence.
    plain=allowed&(cls==12)&~feature
    carried=allowed&~plain
    blend=support.get('blend_weight',np.ones(shape,np.float32))
    minimum=support.get('minimum_land_height_m',np.full(shape,-np.inf,np.float32))
    if blend.shape!=shape or minimum.shape!=shape or np.any((blend<0)|(blend>1)) or not np.isfinite(blend).all():raise ValueError('Blend/shore shape or range')
    shift=np.zeros(shape,np.float64)
    shift[carried]=blend[carried]*np.maximum(target[carried]-oldbase[carried],0)
    shift[carried]=np.maximum(shift[carried],minimum[carried]-np.minimum(fields['z_start'][carried],reference[carried]))
    # R135: cap the realised base and summit rise together, never squash headroom.
    absolute=['z_start','ceiling']
    high=np.maximum(fields['z_start'].astype(float),reference.astype(float))
    finite=np.isfinite(fields['ceiling']);high[finite]=np.maximum(high[finite],fields['ceiling'][finite])
    for name,domain in (('upl_mean',fields['upl_type']>0),('upl_peak',fields['upl_type']>0),('lone_target',fields['lone_target']>0)):
        high[domain]=np.maximum(high[domain],fields[name][domain])
    shift[carried]=np.minimum(shift[carried],np.maximum(cap-high[carried],0))
    for name in absolute:
        m=carried&np.isfinite(out[name]);out[name][m]=(out[name][m].astype(float)+shift[m]).astype(out[name].dtype)
    for name,domain in (('upl_mean',fields['upl_type']>0),('upl_peak',fields['upl_type']>0),('lone_target',fields['lone_target']>0),('canyon_base',fields['canyon_h']>0)):
        m=carried&domain;out[name][m]=(out[name][m].astype(float)+shift[m]).astype(out[name].dtype)
    plain_datum=reference.astype(float)+blend*(target-reference.astype(float))
    plain_datum[plain]=np.maximum(plain_datum[plain],minimum[plain])
    out['z_start'][plain]=plain_datum[plain]
    source_reference=reference.copy();source_reference[carried]=(reference[carried].astype(float)+shift[carried]).astype(reference.dtype)
    source_reference[plain]=plain_datum[plain]
    if np.any(out['z_start'][allowed]<minimum[allowed]-.002) or np.any(source_reference[allowed]<minimum[allowed]-.002):raise ValueError('Planetary cap incompatible with dry-shore minimum')
    if not np.isfinite(support['water_surface_m'][water]).all():raise ValueError('Selected water datum')
    out['z_start'][water]=support['water_surface_m'][water];source_reference[water]=support['water_surface_m'][water]
    # Marker arrays travel in the field, so consumers cannot silently reload the
    # original reference. Relative depths and process parameters are untouched.
    out.update(source_reference_m=source_reference,source_plain_datum_m=plain_datum.astype(np.float32),
        source_plain_active=plain,source_feature_shift_m=shift.astype(np.float32),
        source_selected_water=water.copy(),source_support_active=allowed|water,
        source_minimum_land_height_m=minimum.astype(np.float32))
    summary=dict(schema='terrain-source-carry-v1',binding=support['binding'],plain_cells=int(plain.sum()),
        feature_cells=int(carried.sum()),selected_water_cells=int(water.sum()),transition_cells=int(np.count_nonzero(allowed&(blend<1))),
        feature_rise_range_m=[float(shift[carried].min()),float(shift[carried].max())] if carried.any() else None,
        global_plain_mean_revalidated=False,terrain_complete=False)
    return out,summary


def reference_from_field(field,window,fallback):
    if 'source_reference_m' in field:
        return field['source_reference_m'][window].astype(fallback.dtype)
    if 'source_support_active' not in field:
        return fallback
    # The dense reference is reconstructible from the small carry markers.
    # Keeping it out of the Stage C NPZ saves ~89 MiB compressed on LP.
    out=fallback.copy()
    active=field['source_support_active'][window]
    plain=field['source_plain_active'][window]
    water=field['source_selected_water'][window]
    carried=active & ~plain & ~water
    shift=field['source_feature_shift_m'][window]
    out[carried]=(out[carried].astype(float)+shift[carried]).astype(out.dtype)
    out[plain]=field['source_plain_datum_m'][window][plain]
    out[water]=field['z_start'][window][water]
    return out


def plain_base_from_field(field,window,fallback):
    if 'source_plain_active' not in field:return fallback
    out=fallback.copy();mask=field['source_plain_active'][window]
    out[mask]=field['source_plain_datum_m'][window][mask]
    return out


def feature_shift_from_field(field,window):
    return field['source_feature_shift_m'][window] if 'source_feature_shift_m' in field else None


def minimum_from_field(field,window):
    return field['source_minimum_land_height_m'][window] if 'source_minimum_land_height_m' in field else None


def enforce_minimum(height,minimum):
    if minimum is None:return height,{}
    if minimum.shape!=height.shape or np.isnan(minimum).any() or np.isposinf(minimum).any():raise ValueError('Source minimum registration')
    low=np.isfinite(minimum)&(height<minimum)
    report=dict(cells_raised=int(low.sum()),worst_shortfall_m=float(np.max(minimum[low]-height[low])) if low.any() else 0.0)
    if not low.any():return height,report
    out=height.copy();out[low]=minimum[low]
    return out,report


def island_pre_target(peak,fraction,shift=None):
    # A fixed fraction of an absolute peak attenuates a new datum. Apply the
    # fraction to the original height, then carry the full datum increment.
    if shift is None:return fraction*peak
    return fraction*(peak-shift)+shift


def feather_comparison_reference(field,window,old_pre,old_reference):
    if 'source_reference_m' not in field:return old_pre
    return old_pre.astype(float)+(field['source_reference_m'][window].astype(float)-old_reference.astype(float))
