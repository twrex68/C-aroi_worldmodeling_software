# REUSE CHECK v19: extend v18 raw routing and the saved source-tree inventory; see make_source_support_v19.py.
# REUSE CHECK: v14 extends v13 verified import with optional missing-bed lift; see parent-pinned patcher.
"""Optional registered source-boundary carry and approved sparse physical-lake input.

REUSE CHECK: v1 is retained bit-for-bit before the added approved_lake_cells reader;
see CODE_INTEGRATION_RECORD_2026-10-19.md for source comparison and scope.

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


def approved_lake_cells(approval_path, project_root, shape):
    """Read exact approved sparse bed cells; return no terrain modification.

    Feature IDs are in an independent physical namespace. Legacy partition
    lake IDs must never be used as replacements for these IDs.
    """
    root = Path(project_root).resolve()
    approval_path = Path(approval_path).resolve()
    if not approval_path.is_relative_to(root):
        raise ValueError("Approval path lies outside project root")
    record = json.loads(approval_path.read_text(encoding="utf-8"))
    rows = record.get("accepted_lakes")
    if record.get("approved") is not True or not isinstance(rows, list) or not rows:
        raise ValueError("Approved nonempty physical-lake list required")

    def checked(ref):
        path = (root / ref["path"]).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("Physical-lake input outside project or missing")
        if _identity(path) != ref["sha256"]:
            raise ValueError(f"Physical-lake input hash mismatch: {path}")
        return path

    for key in ("review", "plate"):
        if key in record:
            checked(record[key])

    output = []
    codes = set()
    for row in rows:
        control = json.loads(checked(row["control"]).read_text(encoding="utf-8"))
        code = int(control["code"])
        if code <= 0 or code in codes:
            raise ValueError("Physical lake codes must be distinct positive integers")
        codes.add(code)
        surface = float(row["surface_m"])
        if not np.isfinite(surface) or float(control["surface_m"]) != surface:
            raise ValueError("Approved and control water levels differ")
        y0, x0 = map(int, control["origin_native_yx"])
        h, w = map(int, control["shape"])
        if h <= 0 or w <= 0 or y0 < 0 or x0 < 0 or y0 + h > shape[0] or x0 + w > shape[1]:
            raise ValueError("Physical lake lies outside native grid")
        with np.load(checked(row["payload"]), allow_pickle=False) as payload:
            yy = np.asarray(payload["cell_y"], np.int64)
            xx = np.asarray(payload["cell_x"], np.int64)
            depth = np.asarray(payload["depth_m"], np.float64)
        if yy.ndim != 1 or yy.shape != xx.shape or yy.shape != depth.shape or yy.size == 0:
            raise ValueError("Invalid sparse physical-lake payload shape")
        if np.any(yy < 0) or np.any(yy >= h) or np.any(xx < 0) or np.any(xx >= w):
            raise ValueError("Physical lake cell outside approved control")
        if not np.isfinite(depth).all() or np.any(depth <= 0):
            raise ValueError("Physical lake depth must be finite and positive")
        flat = (yy + y0) * shape[1] + xx + x0
        if np.unique(flat).size != flat.size:
            raise ValueError("Duplicate physical-lake cell")
        if not np.isclose(float(depth.max()), float(row["maximum_depth_m"]), rtol=0, atol=1e-8):
            raise ValueError("Physical lake maximum differs from approval")
        output.append(dict(code=code, flat_index=flat, native_width=int(shape[1]), depth_m=depth, surface_m=surface,
                           control_sha256=row["control"]["sha256"], payload_sha256=row["payload"]["sha256"]))
    all_flat = np.concatenate([row["flat_index"] for row in output])
    if np.unique(all_flat).size != all_flat.size:
        raise ValueError("Approved physical lakes overlap")
    return output


def align_approved_lakes(rows, height, cls, legacy_lake_id, origin_yx=(0, 0)):
    """Check final water against approved beds; return sparse physical fields.

    The legacy IDs establish water ownership only. They are not copied into
    the independent physical feature-ID namespace.
    """
    if height.shape != cls.shape or height.shape != legacy_lake_id.shape:
        raise ValueError("Physical-lake alignment grid mismatch")
    y0, x0 = map(int, origin_yx)
    h, w = height.shape
    if y0 < 0 or x0 < 0 or h <= 0 or w <= 0:
        raise ValueError("Invalid physical-lake window")
    local_flat, codes, surfaces, beds, depths = [], [], [], [], []
    for row in rows:
        native_flat = row["flat_index"]
        native_width = row.get("native_width")
        if native_width is None:
            raise ValueError("Native grid width missing from approved row")
        yy, xx = np.divmod(native_flat, native_width)
        ly, lx = yy - y0, xx - x0
        if np.any(ly < 0) or np.any(ly >= h) or np.any(lx < 0) or np.any(lx >= w):
            raise ValueError("Approved physical lake lies outside selected window")
        flat = ly * w + lx
        surface = float(row["surface_m"])
        depth = row["depth_m"]
        source_water = (cls[ly, lx] == 2) | (legacy_lake_id[ly, lx] > 0)
        if not np.all(source_water):
            raise ValueError("Approved physical lake crosses non-lake source cells")
        if not np.allclose(height[ly, lx], surface, rtol=0, atol=1e-3):
            raise ValueError("Final water surface differs from approved physical lake")
        local_flat.append(flat)
        codes.append(np.full(flat.shape, row["code"], np.int32))
        surfaces.append(np.full(flat.shape, surface, np.float64))
        depths.append(depth)
        beds.append(surface - depth)
    return dict(flat_index=np.concatenate(local_flat), feature_id=np.concatenate(codes),
                water_surface_m=np.concatenate(surfaces), bed_elevation_m=np.concatenate(beds),
                depth_m=np.concatenate(depths))


def physical_lake_inventory(physical, area_km2, legacy_lake_id):
    """Summarize independent physical IDs without claiming routed outlets."""
    if area_km2.shape != legacy_lake_id.shape:
        raise ValueError("Physical-lake area and legacy ID grids differ")
    flat = physical["flat_index"]
    ids = physical["feature_id"]
    if (flat.ndim != 1 or np.any(flat < 0) or np.any(flat >= area_km2.size)
            or np.unique(flat).size != flat.size):
        raise ValueError("Invalid physical-lake cell indices")
    a = area_km2.ravel()[flat]
    if not np.isfinite(a).all() or np.any(a <= 0):
        raise ValueError("Invalid physical-lake cell areas")
    rows = []
    for code in np.unique(ids):
        sel = ids == code
        surface = physical["water_surface_m"][sel]
        bed = physical["bed_elevation_m"][sel]
        depth = physical["depth_m"][sel]
        weights = a[sel]
        if (not np.isfinite(surface).all() or not np.isfinite(bed).all()
                or not np.isfinite(depth).all() or np.any(depth <= 0)
                or np.max(np.abs(surface - surface[0])) > 1e-8
                or not np.allclose(surface - bed, depth, rtol=0, atol=1e-8)):
            raise ValueError("Invalid physical-lake surface, bed or depth")
        rows.append(dict(feature_id=int(code), cells=int(sel.sum()),
            area_km2=float(weights.sum()), surface_m=float(surface[0]),
            bed_min_m=float(bed.min()), bed_mean_m=float(np.average(bed, weights=weights)),
            depth_mean_m=float(np.average(depth, weights=weights)),
            depth_max_m=float(depth.max()), storage_km3=float(np.sum(depth * weights) * 1e-3),
            legacy_lake_ids=[int(v) for v in np.unique(legacy_lake_id.ravel()[flat[sel]])],
            routed_outlet_qualified=False))
    return rows


def migrate_water_identities(legacy, kind, feature, regional_code, ledger,
                             regional_pool_feature_code):
    """Carry pool IDs separately from flowing-water feature codes.

    Port of the verified native Carry migration rule. ``kind`` uses 1 for
    water and 2 for a protected water island. Reservations are input data;
    they are never inferred from feature names or the old partition ID.
    """
    if not all(a.shape == legacy.shape for a in (kind, feature, regional_code)):
        raise ValueError("Water identity registration")
    lake = legacy.astype(np.int32, copy=True)
    body = np.zeros(legacy.shape, np.int32)
    wet = kind == 1
    replaced = {r["legacy_lake_id"] for row in ledger["named_lakes"]
                for r in row["source_legacy_ids"]}
    if np.any(np.isin(legacy, list(replaced)) & ~wet & (kind != 2)):
        raise ValueError("Original replaced lake has unsupported current cells")
    lake[wet | (kind == 2)] = 0
    body[wet] = feature[wet]
    for row in ledger["named_lakes"]:
        use = wet & (feature == row["feature_code"])
        lake[use] = row["reserved_production_lake_id"]
    regional = wet & (feature == regional_pool_feature_code) & (regional_code > 0)
    body[regional] = regional_code[regional]
    for row in ledger["intermediate_basin_reservations"]:
        use = regional & (regional_code == row["basin_code"])
        lake[use] = row["reserved_production_lake_id"]
    return dict(lake_id=lake, water_body_code=body, active=wet | (kind == 2))


def attach_physical_water(fields, physical, regional_code, ledger,
                          regional_pool_feature_code):
    """Attach source water, bed, depth and IDs without changing terrain math.

    ``physical`` comes from an explicitly bound native source reader. The
    caller must separately apply island elevation and driver protection rules.
    Uncalled, the v2 path is byte-identical. This is pre-fit source, not a
    hydraulic or final-terrain acceptance operation.
    """
    legacy = fields["lake_id"]
    shape = legacy.shape
    names = ("kind", "feature_id", "solid_m", "water_m", "depth_m")
    if any(physical[name].shape != shape for name in names) or regional_code.shape != shape:
        raise ValueError("Physical water window registration")
    wet = physical["kind"] == 1
    island = physical["kind"] == 2
    if (not np.isfinite(physical["water_m"][wet]).all()
            or not np.isfinite(physical["solid_m"][wet | island]).all()
            or not np.isfinite(physical["depth_m"][wet]).all()
            or np.any(physical["depth_m"][wet] < 0)):
        raise ValueError("Invalid source water surface, bed or depth")
    ids = migrate_water_identities(legacy, physical["kind"],
                                   physical["feature_id"], regional_code, ledger,
                                   regional_pool_feature_code)
    out = fields.copy()
    out.update(legacy_lake_id=legacy.copy(), lake_id=ids["lake_id"],
               water_body_code=ids["water_body_code"],
               source_water_surface_m=physical["water_m"].copy(),
               source_water_bed_m=physical["solid_m"].copy(),
               source_water_depth_m=physical["depth_m"].copy(),
               source_water_feature_id=physical["feature_id"].copy(),
               source_water_active=wet.copy(), source_water_island=island.copy())
    return out


class VerifiedNativeSource:
    """Read selected fields from a hash-bound, independently checked tile set.

    The caller supplies the project root and expected rollout digest. Only one
    compressed tile's requested fields are materialized at a time. This does
    not adopt or publish a terrain generation.
    """
    def __init__(self, project_root, rollout_path, rollout_sha256):
        self.root = Path(project_root).resolve()
        self.rollout_path = Path(rollout_path).resolve()
        if not self.rollout_path.is_relative_to(self.root):
            raise ValueError("Native source rollout outside project")
        if _identity(self.rollout_path) != rollout_sha256:
            raise ValueError("Native source rollout identity mismatch")
        self.rollout = json.loads(self.rollout_path.read_text(encoding="utf-8"))
        if self.rollout.get("passed") is not True or self.rollout.get("full_native_source_tiles_complete") is not True:
            raise ValueError("Native source rollout not verified complete")
        self.groups = self.rollout["groups"]
        if (len(self.groups) == 0 or
                [g["group_number"] for g in self.groups] != list(range(1, len(self.groups) + 1))):
            raise ValueError("Native source group numbering")
        self._group_cache = {}

    def _checked(self, ref):
        path = (self.root / ref["path"]).resolve()
        if not path.is_relative_to(self.root) or not path.is_file():
            raise ValueError("Native source input outside project or missing")
        if path.stat().st_size != ref["bytes"] or _identity(path) != ref["sha256"]:
            raise ValueError("Native source input identity mismatch")
        return path

    def read(self, group_number, tile_id, required_fields):
        """Return selected arrays and the native bounding box, refusing drift."""
        if not isinstance(group_number, int) or group_number < 1 or group_number > len(self.groups):
            raise ValueError("Native source group number")
        if not required_fields or len(set(required_fields)) != len(required_fields) or "native_bbox" in required_fields:
            raise ValueError("Explicit unique native source field selection required")
        if group_number not in self._group_cache:
            row = self.groups[group_number - 1]
            verifier = json.loads(self._checked(row["verifier_control"]).read_text(encoding="utf-8"))
            group = json.loads(self._checked(row["producer_control"]).read_text(encoding="utf-8"))
            if (verifier.get("passed") is not True or group.get("passed") is not True
                    or verifier["group_number"] != group_number
                    or group["group_number"] != group_number
                    or verifier["inputs"]["group_control"]["sha256"] != row["producer_control"]["sha256"]):
                raise ValueError("Native source group verification mismatch")
            tiles = {item["tile_id"]: item for item in group["tiles"]}
            if len(tiles) != len(group["tiles"]):
                raise ValueError("Duplicate native source tile ID")
            self._group_cache[group_number] = tiles
        try:
            row = self._group_cache[group_number][tile_id]
        except KeyError as exc:
            raise ValueError("Native source tile not in verified group") from exc
        box = tuple(map(int, row["bbox"]))
        if box[0] < 0 or box[2] < 0 or box[1] <= box[0] or box[3] <= box[2]:
            raise ValueError("Invalid native source tile bounds")
        shape = (box[1] - box[0], box[3] - box[2])
        if row["cells"] != shape[0] * shape[1]:
            raise ValueError("Native source tile area mismatch")
        path = self._checked(row["payload"])
        with np.load(path, allow_pickle=False) as archive:
            if len(archive.files) != row["field_count"] + 1 or not set(required_fields).issubset(archive.files):
                raise ValueError("Native source tile field inventory mismatch")
            if tuple(map(int, archive["native_bbox"])) != box:
                raise ValueError("Native source tile registration mismatch")
            fields = {name: archive[name] for name in required_fields}
        if any(value.shape != shape or value.dtype == object for value in fields.values()):
            raise ValueError("Native source tile field shape or dtype mismatch")
        return fields, box


def bind_verified_native_tile(native, names, core_fields):
    """Expose an exact saved source tile without changing its terrain math.

    ``native`` must come from VerifiedNativeSource.read. ``names`` maps the
    generic roles below to the saved field names; regional names stay in data.
    ``core_fields`` names existing Stage C arrays to copy from the same tile.
    This is a tile-level contract, not a growth run or final terrain result.
    """
    roles = (
        'reference', 'class', 'lake_id', 'legacy_reference', 'legacy_class',
        'legacy_lake_id', 'plain_datum', 'plain_active', 'feature_shift',
        'selected_water', 'support_active', 'minimum_land', 'water_body_code',
        'water_surface', 'water_bed', 'water_depth', 'water_feature_id',
        'water_island', 'driver_protect', 'driver_outlets',
    )
    if not isinstance(names, dict) or set(names) != set(roles):
        raise ValueError('Exact native role mapping required')
    if len(set(names.values())) != len(names):
        raise ValueError('Duplicate native role source')
    if not core_fields or len(set(core_fields)) != len(core_fields):
        raise ValueError('Explicit unique Stage C core fields required')
    if any(k not in native for k in (*names.values(), *core_fields)):
        raise ValueError('Verified native tile is missing a required field')
    shape = native[names['reference']].shape
    if len(shape) != 2 or any(native[k].shape != shape or native[k].dtype == object
                               for k in (*names.values(), *core_fields)):
        raise ValueError('Native source field registration')

    get = lambda role: native[names[role]]
    wet = get('selected_water')
    island = get('water_island')
    support = get('support_active')
    plain = get('plain_active')
    protect = get('driver_protect')
    outlets = get('driver_outlets')
    if any(a.dtype != np.bool_ for a in (wet, island, support, plain, protect, outlets)):
        raise ValueError('Native source mask dtype')
    # Fine water islands are separately owned solid cells, outside the datum
    # support mask in the verified source; wet and plain cells are inside it.
    if np.any(wet & island) or np.any((wet | plain) & ~support):
        raise ValueError('Native source mask ownership')
    if (not np.isfinite(get('reference')).all()
            or not np.isfinite(get('water_surface')[wet]).all()
            or not np.isfinite(get('water_bed')[wet | island]).all()
            or not np.isfinite(get('water_depth')[wet]).all()):
        raise ValueError('Nonfinite native source height or water')
    if np.any(np.abs(get('water_surface')[wet] - get('water_bed')[wet]
                     - get('water_depth')[wet]) > 1e-6):
        raise ValueError('Native water surface/bed/depth disagree')
    if (np.any(~protect[wet | island]) or np.any(outlets[island])
            or np.any(get('class')[island] != 12)
            or np.any(get('lake_id')[island] != 0)):
        raise ValueError('Native water or island driver ownership')
    if np.any(get('lake_id')[~wet & ~island] != get('legacy_lake_id')[~wet & ~island]):
        raise ValueError('Unrelated lake identity changed')

    out = {key: native[key].copy() for key in core_fields}
    out.update(
        source_reference_m=get('reference').copy(),
        source_cls=get('class').copy(),
        source_lake_id=get('lake_id').copy(),
        source_legacy_reference_m=get('legacy_reference').copy(),
        source_legacy_cls=get('legacy_class').copy(),
        source_legacy_lake_id=get('legacy_lake_id').copy(),
        source_plain_datum_m=get('plain_datum').copy(),
        source_plain_active=plain.copy(),
        source_feature_shift_m=get('feature_shift').copy(),
        source_selected_water=wet.copy(),
        source_support_active=support.copy(),
        source_minimum_land_height_m=get('minimum_land').copy(),
        source_water_body_code=get('water_body_code').copy(),
        source_water_surface_m=get('water_surface').copy(),
        source_water_bed_m=get('water_bed').copy(),
        source_water_depth_m=get('water_depth').copy(),
        source_water_feature_id=get('water_feature_id').copy(),
        source_water_island=island.copy(),
        protect=protect.copy(), outlets=outlets.copy(),
    )
    # z_start may be rounded to the source's float32 working precision while
    # the physical surface is retained in float64; retain both exact arrays.
    if 'z_start' in out and np.any(np.abs(out['z_start'][wet] - out['source_water_surface_m'][wet]) > 1e-4):
        raise ValueError('Wet start differs from source water surface')
    return out


def attach_verified_land_priority(tile, native, names):
    """Copy approved pre-fit bank/valley targets and masks exactly.

    The field-name map is data supplied. This does not decide the later
    continent fit; it prevents its approved source controls from being lost.
    """
    roles = ('design_fixed', 'fixed_bank', 'design_target', 'bank_active',
             'valley_active', 'inner_bank', 'land_target', 'land_shift',
             'legacy_outlets')
    if not isinstance(names, dict) or set(names) != set(roles):
        raise ValueError('Exact native land-priority role mapping required')
    if len(set(names.values())) != len(names) or any(k not in native for k in names.values()):
        raise ValueError('Native land-priority source missing or duplicated')
    shape = tile['source_reference_m'].shape
    if any(native[k].shape != shape or native[k].dtype == object for k in names.values()):
        raise ValueError('Native land-priority field registration')
    get = lambda role: native[names[role]]
    fixed, bank = get('design_fixed'), get('fixed_bank')
    active, valley, inner = get('bank_active'), get('valley_active'), get('inner_bank')
    if any(a.dtype != np.bool_ for a in (fixed, bank, active, valley, inner,
                                        get('legacy_outlets'))):
        raise ValueError('Native land-priority mask dtype')
    if (np.any(bank & ~fixed) or np.any(inner & ~bank)
            or np.any(bank & ~tile['protect'])
            or np.any(tile['outlets'][bank])
            or np.any(inner & ~active)):
        raise ValueError('Native bank ownership or driver protection')
    if (not np.array_equal(get('design_target'), tile['z_start'])
            or not np.isfinite(get('land_target')[active | valley]).all()
            or not np.isfinite(get('land_shift')[active | valley]).all()):
        raise ValueError('Native land-priority target/shift')
    out = tile.copy()
    out.update(
        source_design_fixed=fixed.copy(),
        source_fixed_bank=bank.copy(),
        source_design_target_m=get('design_target').copy(),
        source_bank_active=active.copy(),
        source_valley_active=valley.copy(),
        source_inner_bank=inner.copy(),
        source_land_target_m=get('land_target').copy(),
        source_land_shift_m=get('land_shift').copy(),
        source_legacy_outlets=get('legacy_outlets').copy(),
    )
    return out


import os
import re
import time


def assemble_verified_native_field(reader, contract, partition, legacy_reference,
                                   work_dir, output_npz, bed_completion=None):
    """Build one full-sheet Stage C NPZ from hashed tiles, with bounded RAM.

    Caller verifies the contract/partition/reference file hashes and chooses a
    new output generation. The work directory is retained for recovery/audit;
    no source tile is changed or deleted. A failed assembly leaves no final
    NPZ. This is a data import, not a terrain growth or fitting operation.
    """
    t0 = time.perf_counter()
    shape = tuple(contract['native_shape_yx'])
    if len(shape) != 2 or min(shape) <= 0 or shape[0] * shape[1] != contract['native_cells']:
        raise ValueError('Native source contract shape')
    if legacy_reference.shape != shape or partition['cls'].shape != shape or partition['lake_id'].shape != shape:
        raise ValueError('Legacy source registration')
    completion = (prepare_stamp_bed_completion(reader, contract, partition, legacy_reference, bed_completion)
                  if bed_completion is not None else None)
    work_dir, output_npz = Path(work_dir), Path(output_npz)
    if work_dir.exists() or output_npz.exists() or output_npz.parent.exists():
        raise ValueError('New work and output generation paths required')
    names = contract['native_roles']
    priority = contract['land_priority_roles']
    core = contract['core_fields']
    requested = list(dict.fromkeys((*names.values(), *priority.values(), *core)))
    work_dir.mkdir(parents=True)
    coverage = np.zeros(shape, dtype=np.bool_)
    maps = None
    schema = None
    count = 0
    wet = island = bank = valley = 0
    for group_number, group_row in enumerate(reader.groups, 1):
        control = json.loads(reader._checked(group_row['producer_control']).read_text(encoding='utf-8'))
        for item in control['tiles']:
            native, box = reader.read(group_number, item['tile_id'], requested)
            y0, y1, x0, x1 = box
            if y1 > shape[0] or x1 > shape[1]:
                raise ValueError('Native tile outside contracted sheet')
            window = np.s_[y0:y1, x0:x1]
            if coverage[window].any():
                raise ValueError('Overlapping native source tiles')
            if (not np.array_equal(native[names['legacy_reference']], legacy_reference[window])
                    or not np.array_equal(native[names['legacy_class']], partition['cls'][window])
                    or not np.array_equal(native[names['legacy_lake_id']], partition['lake_id'][window])):
                raise ValueError('Native tile differs from contracted legacy source')
            tile = attach_verified_land_priority(bind_verified_native_tile(native, names, core),
                                                 native, priority)
            tile = apply_stamp_bed_completion(tile, box, completion)
            if maps is None:
                schema = {key: value.dtype.str for key, value in tile.items()}
                if any(re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key) is None for key in schema):
                    raise ValueError('Unsafe native source field key')
                # One sparse file carries every dense array at aligned offsets.
                # This bounds RAM without creating one scratch file per field.
                offsets = {}
                end = 0
                for key, value in tile.items():
                    align = value.dtype.itemsize
                    end = ((end + align - 1) // align) * align
                    offsets[key] = end
                    end += shape[0] * shape[1] * align
                slab = work_dir / 'field.bin'
                with slab.open('wb') as stream:
                    stream.truncate(end)
                maps = {key: np.memmap(slab, mode='r+', dtype=value.dtype,
                                       shape=shape, offset=offsets[key])
                        for key, value in tile.items()}
            if set(tile) != set(maps) or any(tile[k].dtype.str != schema[k] for k in schema):
                raise ValueError('Native source tile schema drift')
            for key, value in tile.items():
                maps[key][window] = value
            coverage[window] = True
            count += 1
            wet += int(tile['source_selected_water'].sum())
            island += int(tile['source_water_island'].sum())
            bank += int(tile['source_bank_active'].sum())
            valley += int(tile['source_valley_active'].sum())
    if maps is None or count != contract['rollout']['tiles'] or not coverage.all():
        raise ValueError('Native source coverage incomplete')
    for value in maps.values():
        value.flush()
    with (work_dir / 'field.bin').open('r+b') as stream:
        os.fsync(stream.fileno())
    output_npz.parent.mkdir(parents=True)
    temporary = work_dir / 'field.tmp.npz'
    with temporary.open('wb') as stream:
        np.savez_compressed(stream, **maps)
        stream.flush()
        os.fsync(stream.fileno())
    # Read every member back and compare cryptographic hashes of its raw bytes.
    # One member is decoded at a time; the 50 arrays are never held in RAM.
    field_hashes = {}
    with np.load(temporary, allow_pickle=False) as archive:
        if set(archive.files) != set(maps):
            raise ValueError('Written Stage C field inventory')
        for key, original in maps.items():
            restored = archive[key]
            if restored.shape != shape or restored.dtype != original.dtype:
                raise ValueError('Written Stage C field registration')
            old_hash = hashlib.sha256(memoryview(original).cast('B')).hexdigest()
            new_hash = hashlib.sha256(memoryview(restored).cast('B')).hexdigest()
            if old_hash != new_hash:
                raise ValueError('Written Stage C field differs from verified tiles')
            field_hashes[key] = new_hash
    os.replace(temporary, output_npz)
    return dict(schema='verified-native-stage-c-import-v1', tiles=count, cells=int(coverage.sum()),
                **({'bed_completion': completion['report']} if completion is not None else {}),
                wet_cells=wet, island_cells=island, bank_cells=bank, valley_cells=valley,
                fields=field_hashes, npz_sha256=_identity(output_npz),
                npz_bytes=output_npz.stat().st_size,
                staging_raw_bytes=sum(v.nbytes for v in maps.values()),
                seconds=round(time.perf_counter() - t0, 3),
                grown_raw_overlaid=False, whole_fits_complete=False,
                terrain_complete=False)



def prepare_verified_native_retry(project_root, work_dir, output_dir,
                                  field_name, table_name, profile_sha256,
                                  producer_name):
    """Archive partial scratch/output, then let the same command restart.

    This is a retained-source restart, not an incremental checkpoint. The
    bounded host cost and retry policy must be accepted before a full import.
    No previous attempt is deleted or overwritten.
    """
    root = Path(project_root).resolve()
    work, out = Path(work_dir), Path(output_dir)
    if (not root.is_dir() or work.is_symlink() or out.is_symlink()
            or work.parent.resolve() != out.parent.resolve()
            or not work.parent.resolve().is_relative_to(root)
            or work.resolve() == out.resolve()
            or not field_name.endswith('.npz') or '/' in field_name or '\\' in field_name
            or not table_name.endswith('.json') or '/' in table_name or '\\' in table_name
            or len(profile_sha256) != 64 or not producer_name.endswith('.py')
            or '/' in producer_name or '\\' in producer_name):
        raise ValueError('Native retry paths outside project or unsafe')
    if work.exists() and not work.is_dir():
        raise ValueError('Native retry work path is not a directory')
    if out.exists() and not out.is_dir():
        raise ValueError('Native retry output path is not a directory')
    if out.exists() and any((out / name).exists() for name in
                            ('COMPLETE.json', 'ACCEPTANCE.json', 'MOVED_TO_F.json')):
        raise ValueError('Native field has a completion or acceptance record')
    final_table = out.exists() and (out / table_name).is_file()
    verified_final = False
    if final_table:
        try:
            report = json.loads((out / table_name).read_text(encoding='utf-8'))
            import_record = report['verified_native_import']
            field = out / field_name
            verified_final = (
                report['producer'] == producer_name
                and report['generation'] == out.name
                and report['source_pre_fit'] is True
                and report['terrain_complete'] is False
                and report['inputs']['verified_native_profile_sha256'] == profile_sha256
                and import_record['terrain_complete'] is False
                and field.is_file() and not field.is_symlink()
                and _identity(field) == import_record['npz_sha256'])
        except (KeyError, TypeError, ValueError, OSError, json.JSONDecodeError):
            verified_final = False
        if not verified_final:
            raise ValueError('Native final table or field cannot be verified for retry')
    if work.exists() and any(p.name not in ('field.bin', 'field.tmp.npz')
                             or p.is_symlink() or not p.is_file() for p in work.iterdir()):
        raise ValueError('Native retry work has unrecognised content')
    allowed_output = {field_name, table_name + '.tmp'}
    if verified_final:
        allowed_output.update((table_name, 'PROVENANCE.json', 'COMPLETE.json.tmp'))
    if out.exists() and any(p.name not in allowed_output
                            or p.is_symlink() or not p.is_file() for p in out.iterdir()):
        raise ValueError('Native retry output has unrecognised content')

    prefix = '_recovery_' + out.name + '_verified_native_'
    prior = sorted(p for p in out.parent.glob(prefix + '[0-9][0-9][0-9][0-9]')
                   if p.is_dir() and not p.is_symlink())
    # A crash between the two renames leaves work inside an unfinished archive.
    # Finish that pair on the next identical invocation before restarting.
    pending = [p for p in prior if (p / 'work').is_dir()
               and not (p / 'work').is_symlink()
               and not (p / 'RETAINED_ATTEMPT.json').exists()]
    if not work.exists() and pending:
        archive = pending[-1]
        if out.exists() and (archive / 'output').exists():
            raise ValueError('Native retry has another partial output')
    elif not work.exists() and not out.exists():
        return None
    elif work.exists() or verified_final:
        used = {int(p.name[-4:]) for p in prior}
        index = next((i for i in range(1, 10000) if i not in used), None)
        if index is None:
            raise ValueError('Native retry archive count exhausted')
        archive = out.parent / f'{prefix}{index:04d}'
        archive.mkdir()
    else:
        raise ValueError('Native retry output exists without recoverable work')
    if not archive.resolve().is_relative_to(root):
        raise ValueError('Native retry archive outside project')
    if work.exists():
        work.rename(archive / 'work')
    if out.exists():
        out.rename(archive / 'output')
    manifest = archive / 'RETAINED_ATTEMPT.json'
    temporary = next((archive / f'RETAINED_ATTEMPT.json.tmp.{i:04d}'
                      for i in range(1, 10000)
                      if not (archive / f'RETAINED_ATTEMPT.json.tmp.{i:04d}').exists()), None)
    if temporary is None:
        raise ValueError('Native retry manifest temp names exhausted')
    with temporary.open('x', encoding='utf-8') as stream:
        json.dump(dict(schema='verified-native-retained-attempt-v1',
                       work=str(work), output=str(out),
                       restart='rebuild from immutable verified source tiles',
                       retained_work=(archive / 'work').exists(),
                       retained_output=(archive / 'output').exists(),
                       verified_final_table=bool(verified_final),
                       selected_profile_sha256=profile_sha256,
                       selected_producer=producer_name), stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, manifest)
    return archive



def assemble_verified_native_window_field(reader, contract, partition,
                                          legacy_reference, base_field_path,
                                          work_dir, output_npz, group_number,
                                          tile_id, max_output_bytes):
    """Make a review-only full-grid NPZ with one exact verified source tile.

    The surrounding ordinary Stage C arrays come from an explicitly hash-bound
    previous field. Source channels outside the selected tile are placeholders;
    the associated table MUST restrict a driver to the tile's global bbox.
    This does not assemble or approve a complete native Stage C generation.
    """
    import zipfile

    t0 = time.perf_counter()
    shape = tuple(contract['native_shape_yx'])
    if (len(shape) != 2 or shape[0] * shape[1] != contract['native_cells']
            or legacy_reference.shape != shape
            or partition['cls'].shape != shape
            or partition['lake_id'].shape != shape):
        raise ValueError('Native window shape and legacy registration')
    names = contract['native_roles']
    priority = contract['land_priority_roles']
    core = contract['core_fields']
    requested = list(dict.fromkeys((*names.values(), *priority.values(), *core)))
    native, box = reader.read(group_number, tile_id, requested)
    y0, y1, x0, x1 = box
    if y1 > shape[0] or x1 > shape[1]:
        raise ValueError('Verified native window outside sheet')
    win = np.s_[y0:y1, x0:x1]
    part_cls = partition['cls']
    part_lake = partition['lake_id']
    if (not np.array_equal(native[names['legacy_reference']], legacy_reference[win])
            or not np.array_equal(native[names['legacy_class']], part_cls[win])
            or not np.array_equal(native[names['legacy_lake_id']], part_lake[win])):
        raise ValueError('Verified tile differs from original partition/reference')
    tile = attach_verified_land_priority(
        bind_verified_native_tile(native, names, core), native, priority)
    base_field_path = Path(base_field_path)
    output_npz = Path(output_npz)
    work_dir = Path(work_dir)
    if work_dir.exists() or output_npz.exists() or output_npz.parent.exists():
        raise ValueError('Fresh window work/output paths required')
    if not isinstance(max_output_bytes, int) or max_output_bytes <= 0:
        raise ValueError('Positive window output limit required')
    with np.load(base_field_path, allow_pickle=False) as base:
        base_keys = set(base.files)
        if base_keys != set(core) | {'protect', 'outlets'}:
            raise ValueError('Base Stage C field inventory differs from source core')
        if not base_keys.issubset(tile):
            raise ValueError('Verified tile field inventory')
        for key in base.files:
            if (base[key].shape != shape or
                    not np.can_cast(base[key].dtype, tile[key].dtype, casting='safe')):
                raise ValueError('Base Stage C field registration: ' + key)
        work_dir.mkdir(parents=True)
        temporary = work_dir / 'window_field.tmp.npz'
        with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED,
                             compresslevel=6, allowZip64=True) as archive:
            for key in tile:
                if key in base_keys:
                    full = base[key]
                elif key in ('source_cls', 'source_legacy_cls'):
                    full = part_cls.copy()
                elif key in ('source_lake_id', 'source_legacy_lake_id'):
                    full = part_lake.copy()
                elif key == 'source_legacy_outlets':
                    full = base['outlets']
                elif key == 'source_design_target_m':
                    # The full-grid review field is invalid outside its one tile.
                    # Avoid a second dense inherited height array there.
                    full = np.zeros(shape, dtype=tile[key].dtype)
                elif key == 'source_minimum_land_height_m':
                    full = np.full(shape, -np.inf, dtype=tile[key].dtype)
                else:
                    full = np.zeros(shape, dtype=tile[key].dtype)
                if not np.can_cast(full.dtype, tile[key].dtype, casting='safe'):
                    raise ValueError('Unsafe window field dtype: ' + key)
                if full.dtype != tile[key].dtype:
                    full = full.astype(tile[key].dtype)
                full[win] = tile[key]
                with archive.open(key + '.npy', 'w', force_zip64=True) as member:
                    np.save(member, full, allow_pickle=False)
                if temporary.stat().st_size > max_output_bytes:
                    raise ValueError('Review window field exceeds output limit')
                del full
        if temporary.stat().st_size > max_output_bytes:
            raise ValueError('Review window field exceeds output limit')
        with temporary.open('r+b') as stream:
            stream.flush()
            os.fsync(stream.fileno())
    # Check every selected member after the durable write, before publication.
    member_hashes = {}
    with np.load(temporary, allow_pickle=False) as written:
        if set(written.files) != set(tile):
            raise ValueError('Written review window field inventory')
        for key, original in tile.items():
            actual = written[key]
            if actual.shape != shape or actual.dtype != original.dtype:
                raise ValueError('Written review window field registration')
            digest = hashlib.sha256(memoryview(np.ascontiguousarray(actual[win])).cast('B')).hexdigest()
            expected = hashlib.sha256(memoryview(np.ascontiguousarray(original)).cast('B')).hexdigest()
            if digest != expected:
                raise ValueError('Written review window differs from verified source: ' + key)
            member_hashes[key] = digest
    output_npz.parent.mkdir(parents=True)
    os.replace(temporary, output_npz)
    return dict(schema='verified-native-window-field-v1', group_number=group_number,
                tile_id=tile_id, native_bbox=list(box),
                window_yxhw=[y0, x0, y1 - y0, x1 - x0], fields=len(tile),
                wet_cells=int(tile['source_selected_water'].sum()),
                island_cells=int(tile['source_water_island'].sum()),
                bank_cells=int(tile['source_bank_active'].sum()),
                field_sha256=_identity(output_npz),
                field_bytes=output_npz.stat().st_size,
                selected_member_sha256=member_hashes,
                seconds=round(time.perf_counter() - t0, 3),
                source_pre_fit=True, terrain_complete=False,
                valid_only_for_exact_window=True)



def assemble_verified_native_windows_field(reader, contract, partition,
                                           legacy_reference, base_field_path,
                                           work_dir, output_npz, selections,
                                           max_output_bytes):
    """Build one review-only full-grid field for disjoint exact Carry tiles.

    v12's single-tile function stays unchanged. This opt-in path amortizes the
    full-grid context copy across bounded qualification cases. Each allowed
    driver window and each tile's selected-member hashes remain explicit.
    """
    import zipfile

    t0 = time.perf_counter()
    shape = tuple(contract['native_shape_yx'])
    if (len(shape) != 2 or shape[0] * shape[1] != contract['native_cells']
            or legacy_reference.shape != shape
            or partition['cls'].shape != shape
            or partition['lake_id'].shape != shape):
        raise ValueError('Native windows shape and legacy registration')
    if not isinstance(selections, (list, tuple)) or len(selections) < 2:
        raise ValueError('At least two selected verified windows required')
    if not isinstance(max_output_bytes, int) or max_output_bytes <= 0:
        raise ValueError('Positive window output limit required')
    base_field_path = Path(base_field_path)
    output_npz = Path(output_npz)
    work_dir = Path(work_dir)
    if work_dir.exists() or output_npz.exists() or output_npz.parent.exists():
        raise ValueError('Fresh windows work/output paths required')

    names = contract['native_roles']
    priority = contract['land_priority_roles']
    core = contract['core_fields']
    requested = list(dict.fromkeys((*names.values(), *priority.values(), *core)))
    part_cls = partition['cls']
    part_lake = partition['lake_id']
    tiles = []
    seen = set()
    for group_number, tile_id in selections:
        if (group_number, tile_id) in seen:
            raise ValueError('Duplicate verified native window')
        seen.add((group_number, tile_id))
        native, box = reader.read(group_number, tile_id, requested)
        y0, y1, x0, x1 = box
        if y0 < 0 or x0 < 0 or y1 > shape[0] or x1 > shape[1]:
            raise ValueError('Verified native window outside sheet')
        for prior in tiles:
            py0, py1, px0, px1 = prior['box']
            if y0 < py1 and py0 < y1 and x0 < px1 and px0 < x1:
                raise ValueError('Overlapping verified native windows')
        win = np.s_[y0:y1, x0:x1]
        if (not np.array_equal(native[names['legacy_reference']], legacy_reference[win])
                or not np.array_equal(native[names['legacy_class']], part_cls[win])
                or not np.array_equal(native[names['legacy_lake_id']], part_lake[win])):
            raise ValueError('Verified tile differs from original partition/reference')
        tile = attach_verified_land_priority(
            bind_verified_native_tile(native, names, core), native, priority)
        tiles.append(dict(group_number=group_number, tile_id=tile_id,
                          box=box, win=win, fields=tile))
    first = tiles[0]['fields']
    for record in tiles[1:]:
        if set(record['fields']) != set(first):
            raise ValueError('Verified tile field inventory differs')
        for key in first:
            if record['fields'][key].dtype != first[key].dtype:
                raise ValueError('Verified tile field dtype differs: ' + key)

    with np.load(base_field_path, allow_pickle=False) as base:
        base_keys = set(base.files)
        if base_keys != set(core) | {'protect', 'outlets'}:
            raise ValueError('Base Stage C field inventory differs from source core')
        if not base_keys.issubset(first):
            raise ValueError('Verified tile field inventory')
        for key in base.files:
            if (base[key].shape != shape or
                    not np.can_cast(base[key].dtype, first[key].dtype, casting='safe')):
                raise ValueError('Base Stage C field registration: ' + key)
        work_dir.mkdir(parents=True)
        temporary = work_dir / 'windows_field.tmp.npz'
        with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED,
                             compresslevel=6, allowZip64=True) as archive:
            for key in first:
                if key in base_keys:
                    full = base[key]
                elif key in ('source_cls', 'source_legacy_cls'):
                    full = part_cls.copy()
                elif key in ('source_lake_id', 'source_legacy_lake_id'):
                    full = part_lake.copy()
                elif key == 'source_legacy_outlets':
                    full = base['outlets']
                elif key == 'source_design_target_m':
                    full = np.zeros(shape, dtype=first[key].dtype)
                elif key == 'source_minimum_land_height_m':
                    full = np.full(shape, -np.inf, dtype=first[key].dtype)
                else:
                    full = np.zeros(shape, dtype=first[key].dtype)
                if not np.can_cast(full.dtype, first[key].dtype, casting='safe'):
                    raise ValueError('Unsafe windows field dtype: ' + key)
                if full.dtype != first[key].dtype:
                    full = full.astype(first[key].dtype)
                for record in tiles:
                    full[record['win']] = record['fields'][key]
                with archive.open(key + '.npy', 'w', force_zip64=True) as member:
                    np.save(member, full, allow_pickle=False)
                if temporary.stat().st_size > max_output_bytes:
                    raise ValueError('Review windows field exceeds output limit')
                del full
        if temporary.stat().st_size > max_output_bytes:
            raise ValueError('Review windows field exceeds output limit')
        with temporary.open('r+b') as stream:
            stream.flush()
            os.fsync(stream.fileno())

    for record in tiles:
        record['member_hashes'] = {}
    with np.load(temporary, allow_pickle=False) as written:
        if set(written.files) != set(first):
            raise ValueError('Written review windows field inventory')
        for key in first:
            actual = written[key]
            if actual.shape != shape or actual.dtype != first[key].dtype:
                raise ValueError('Written review windows field registration')
            for record in tiles:
                original = record['fields'][key]
                digest = hashlib.sha256(memoryview(np.ascontiguousarray(actual[record['win']])).cast('B')).hexdigest()
                expected = hashlib.sha256(memoryview(np.ascontiguousarray(original)).cast('B')).hexdigest()
                if digest != expected:
                    raise ValueError('Written review window differs from verified source: ' + key)
                record['member_hashes'][key] = digest
    output_npz.parent.mkdir(parents=True)
    os.replace(temporary, output_npz)
    field_hash = _identity(output_npz)
    field_bytes = output_npz.stat().st_size
    windows = []
    for record in tiles:
        y0, y1, x0, x1 = record['box']
        tile = record['fields']
        windows.append(dict(schema='verified-native-window-field-v1',
                            group_number=record['group_number'],
                            tile_id=record['tile_id'], native_bbox=list(record['box']),
                            window_yxhw=[y0, x0, y1 - y0, x1 - x0],
                            fields=len(tile),
                            wet_cells=int(tile['source_selected_water'].sum()),
                            island_cells=int(tile['source_water_island'].sum()),
                            bank_cells=int(tile['source_bank_active'].sum()),
                            field_sha256=field_hash, field_bytes=field_bytes,
                            selected_member_sha256=record['member_hashes'],
                            source_pre_fit=True, terrain_complete=False,
                            valid_only_for_exact_window=True))
    return dict(schema='verified-native-windows-field-v1',
                windows=windows, field_sha256=field_hash,
                field_bytes=field_bytes,
                seconds=round(time.perf_counter() - t0, 3),
                source_pre_fit=True, terrain_complete=False,
                valid_only_for_registered_windows=True)



def prepare_stamp_bed_completion(reader, contract, partition, legacy_reference, config):
    """Replay S(x) and complete its omitted interior, in metres before growth.

    Eligibility comes from the real driver's raised-bed preparation trace.
    The original 10-km band is unchanged. Outside it recorded A(x) must be
    zero; delta=S-A. Equal increments move starts and local constraints.
    The donor search and Gaussian support must be provably complete. No
    range-wide inference, cap interpretation, or bank/water edit is allowed.
    """
    from scipy import ndimage as nd
    root = Path(config['project_root'])
    def checked(ref):
        p = (root / ref['path']).resolve()
        if not p.is_relative_to(root) or _identity(p) != ref['sha256']:
            raise ValueError('Bed-completion input identity: ' + str(p))
        return p
    trace = json.loads(checked(config['trace']).read_text(encoding='utf-8'))
    plan = json.loads(checked(config['native_plan']).read_text(encoding='utf-8'))
    geometry = json.loads(checked(config['source_geometry']).read_text(encoding='utf-8'))
    if (trace['status'] != 'READ_ONLY_PREPARATION_TRACE_NO_GROWTH_NO_ADOPTION'
            or trace['driver_sha256'] != config['trace_driver']['sha256']):
        raise ValueError('Unqualified preparation trace')
    checked(config['trace_driver']); checked(config['source_field'])
    if config['rollout'] != contract['rollout']:
        raise ValueError('Bed-completion rollout differs from native source')
    dy, dx = float(geometry['dy_km']), float(geometry['dx_km'])
    sigma = 5. / ((dy + dx) / 2.)
    support = int(4 * sigma + .5)
    shape = tuple(contract['native_shape_yx'])
    labels, count = nd.label(partition['cls'] == 5, np.ones((3, 3), bool))
    objects = nd.find_objects(labels)
    groups = {t: g['group_number'] for g in plan['groups'] for t in g['tile_ids']}
    roles = config['bed_roles']
    keys = list(dict.fromkeys(roles.values()))
    indices, increments, rows, sources = [], [], [], {}
    ids = [int(r['lone']) for r in trace['rows']]
    if len(ids) != len(set(ids)) or not ids:
        raise ValueError('Duplicate or empty bed eligibility')
    for row in trace['rows']:
        ident = int(row['lone']); sl = objects[ident - 1]
        mask0 = labels[sl] == ident
        full_count = int(mask0.sum())
        cy, cx = map(int, row['source_yx'])
        if labels[cy,cx] != ident:
            raise ValueError('Preparation source core registration changed')
        for pad in (100, 200):
            box = (max(0, sl[0].start-pad), min(shape[0], sl[0].stop+pad),
                   max(0, sl[1].start-pad), min(shape[1], sl[1].stop+pad))
            h, w = box[1]-box[0], box[3]-box[2]
            if h*w > 1500000:
                raise ValueError('Bed-completion context exceeds qualification budget')
            q = {}; covered = np.zeros((h,w), bool)
            for item in plan['tiles']:
                a,b,c,d = item['bbox']
                y0,y1,x0,x1 = max(a,box[0]),min(b,box[1]),max(c,box[2]),min(d,box[3])
                if y0>=y1 or x0>=x1: continue
                native,bounds = reader.read(groups[item['id']], item['id'], keys)
                if list(bounds) != item['bbox']: raise ValueError('Native plan registration')
                src = np.s_[y0-a:y1-a,x0-c:x1-c]
                dst = np.s_[y0-box[0]:y1-box[0],x0-box[2]:x1-box[2]]
                if covered[dst].any(): raise ValueError('Overlapping context ownership')
                covered[dst] = True
                for k,source_name in roles.items():
                    v = native[source_name]
                    if k not in q: q[k] = np.empty((h,w), v.dtype)
                    q[k][dst] = v[src]
                ref = reader._group_cache[groups[item['id']]][item['id']]['payload']
                sources[ref['path']] = ref
            if not covered.all(): raise ValueError('Incomplete verified context')
            iy,ix = cy-box[0],cx-box[2]
            mask = q['lone_stamp_label'] == q['lone_stamp_label'][iy,ix]
            if (mask.sum()!=full_count or mask[[0,-1],:].any() or mask[:,[0,-1]].any()
                    or not np.array_equal(mask, labels[box[0]:box[1],box[2]:box[3]]==ident)):
                raise ValueError('Incomplete or changed source stamp')
            cls = q['legacy_cls']; stamp = np.isin(cls,(4,5))
            donors = (q['upl_type']!=0)&~stamp&~np.isin(cls,(0,1,2))&(q['legacy_lake_id']==0)
            if not donors.any(): raise ValueError('Missing donor support')
            dist,(ny,nx) = nd.distance_transform_edt(~donors,sampling=(dy,dx),return_indices=True)
            yy,xx = np.indices((h,w))
            omitted = np.minimum.reduce(((yy+1)*dy,(h-yy)*dy,(xx+1)*dx,(w-xx)*dx))
            needed = nd.maximum_filter(mask,size=2*support+1,mode='constant')
            clearance = float((omitted-dist)[needed].min())
            if clearance>0: break
        if clearance<=0: raise ValueError('Incomplete donor/Gaussian support')
        active = mask&~q['driver_protect']&(q['u_shape']>0)&(q['cls']==5)
        if active.sum()!=row['px']: raise ValueError('Preparation active footprint changed')
        peak = np.unravel_index(np.argmax(np.where(active,q['reference_m'],-np.inf)),mask.shape)
        if peak != (iy,ix): raise ValueError('Native source core differs from preparation trace')
        original = q['ceiling']-q['feature_shift_m']-q['land_shift_m']
        rise = np.where(donors,np.maximum(original-q['legacy_reference_m'],0),0)
        smooth = nd.gaussian_filter(rise[ny,nx],sigma)
        replay = np.where(stamp&(dist<=10),smooth,0)
        error = float(np.abs(replay-q['stamp_base_nominal_rise_m'])[mask].max())
        if error>=.001: raise ValueError('Inherited source rise replay mismatch')
        if not (mask&(q['stamp_base_applied_rise_m']>0)).any():
            raise ValueError('Driver bed eligibility lacks inherited source lift')
        writable = active&~q['design_fixed']
        far = writable&(dist>10)
        if np.any(np.abs(q['stamp_base_applied_rise_m'][far])>.001):
            raise ValueError('Interior lift already applied')
        delta = np.where(far, np.maximum(smooth-q['stamp_base_applied_rise_m'],0), 0)
        changed = delta>0
        held = (q['fixed_bank']|q['bank_active']|
                q['selected_water']|np.isin(q['cls'],(0,1,2))|(q['u_shape']<=0))
        if np.any(changed&held): raise ValueError('Bed completion touches water/bank/held domain')
        if np.any((q['ceiling']+delta)[changed]>8424.):
            raise ValueError('Planetary cap requires interpretation')
        if not np.isfinite(delta).all(): raise ValueError('Nonfinite bed completion')
        gy,gx = np.nonzero(changed)
        indices.append((gy+box[0])*shape[1]+gx+box[2]); increments.append(delta[changed])
        rows.append(dict(lone=ident,source_yx=[cy,cx],footprint_cells=int(mask.sum()),
            active_footprint_cells=int(active.sum()),changed_cells=int(changed.sum()),donor_clearance_km=clearance,
            replay_error_m=error,core_added_rise_m=float(delta[iy,ix]),
            core_target_before_m=float(q['lone_target'][iy,ix]),
            core_target_after_m=float(q['lone_target'][iy,ix]+delta[iy,ix])))
    index = np.concatenate(indices); delta = np.concatenate(increments)
    order = np.argsort(index); index,delta=index[order],delta[order]
    if len(index)>1 and np.any(np.diff(index)<=0): raise ValueError('Duplicate changed cells')
    return dict(index=index,delta=delta,shape=shape,report=dict(
        schema='stamp-bed-completion-v1',config=config,rows=rows,
        changed_cells=len(index),source_tiles=list(sources.values()),
        source_metric_km=[dy,dx],raw_native_source_retained=True,
        effective_fields=('z_start','ceiling','lone_target'),
        terrain_complete=False,range_fields_changed=False))


def apply_stamp_bed_completion(tile, box, completion):
    """Apply sparse, qualified increments inside the existing tile import."""
    if completion is None: return tile
    y0,y1,x0,x1 = box; width = completion['shape'][1]
    index = completion['index']; lo,hi=np.searchsorted(index,[y0*width,y1*width])
    selected=index[lo:hi]; xs=selected%width; keep=(xs>=x0)&(xs<x1)
    ys=selected[keep]//width-y0; xs=xs[keep]-x0
    delta=np.zeros((y1-y0,x1-x0),np.float64)
    delta[ys,xs]=completion['delta'][lo:hi][keep]
    out=tile.copy()
    for key in ('z_start','ceiling','lone_target'):
        out[key]=tile[key].copy()
        out[key][ys,xs] += delta[ys,xs]
        if not np.allclose(out[key][ys,xs]-tile[key][ys,xs],delta[ys,xs],rtol=0,atol=1e-9):
            raise ValueError('Unequal start/constraint lift after dtype conversion')
    out['source_stamp_bed_completion_m']=delta
    return out



def native_downstream_field(field, window, height):
    """Validate the existing source contract without rewriting class or IDs.

    Water surface (float64 physical datum) and working height (float32) remain
    separate. Flowing wet pixels need not have a positive pool/lake ID. Legacy
    class-3 channels remain in consumers' own water/lock predicates as before.
    The caller must opt in; legacy entry points and mathematics are unchanged.
    """
    names=('source_cls','source_lake_id','source_selected_water',
           'source_water_island','source_water_surface_m','source_water_bed_m',
           'source_water_depth_m','source_water_feature_id','source_water_body_code',
           'source_reference_m','source_minimum_land_height_m','protect','outlets',
           'source_fixed_bank','source_valley_active','z_start')
    missing=[name for name in names if name not in field]
    if missing:raise ValueError('Incomplete native downstream source: '+str(missing))
    q={name:field[name][window] for name in names}
    if any(v.shape!=height.shape for v in q.values()):raise ValueError('Native source registration')
    wet=q['source_selected_water'];island=q['source_water_island']
    for name in ('source_selected_water','source_water_island','protect','outlets',
                 'source_fixed_bank','source_valley_active'):
        if q[name].dtype!=np.bool_:raise ValueError('Native mask dtype: '+name)
    cls=q['source_cls'];lake=q['source_lake_id']
    water=np.isin(cls,(0,1,2))|(lake>0)|wet
    minimum=q['source_minimum_land_height_m']
    if (np.any(water&island) or np.any(water&np.isfinite(minimum))
            or np.any(wet&~q['protect']) or np.any(island&q['outlets'])
            or np.isnan(minimum).any() or np.isposinf(minimum).any()):
        raise ValueError('Native water/island/floor ownership')
    surface=q['source_water_surface_m'];bed=q['source_water_bed_m'];depth=q['source_water_depth_m']
    if (not np.isfinite(surface[wet]).all() or not np.isfinite(bed[wet|island]).all()
            or not np.isfinite(depth[wet]).all() or np.any(depth[wet]<0)
            or np.any(np.abs(surface[wet]-bed[wet]-depth[wet])>1e-6)
            or np.any(np.abs(q['z_start'][wet].astype(float)-surface[wet])>1e-4)):
        raise ValueError('Native physical surface/solid/depth contract')
    if not np.array_equal(height[wet],q['z_start'][wet]):raise ValueError('Selected water datum lost upstream')
    if np.any(height<minimum):raise ValueError('Dry-shore minimum lost upstream')
    held=(q['protect']|q['outlets']|wet|island|q['source_fixed_bank']|q['source_valley_active'])
    # Physical bed/depth/IDs are retained in the immutable field, never refitted.
    return dict(cls=cls,lake=lake,water=water,wet=wet,island=island,held=held,
                minimum=minimum,reference=q['source_reference_m'],
                summary=dict(selected_water_cells=int(wet.sum()),island_cells=int(island.sum()),
                    explicit_water_outside_class_pool=int((wet&~(np.isin(cls,(0,1,2))|(lake>0))).sum()),
                    held_cells=int(held.sum()),physical_fields_retained_in_source=True))


def check_native_downstream(native, before, after):
    """Fail before publication; never repair a failed constraint by restoration."""
    if native is None:return {}
    held=native['held'];floor=native['minimum']
    report=dict(finite=bool(np.isfinite(after).all()),
                held_bit_exact=bool(np.array_equal(after[held],before[held])),
                minimum_preserved=bool(not np.any(after<floor)),
                cap_preserved=bool(np.max(after)<=8424.001))
    if not all(report.values()):raise ValueError('Native downstream invariant: '+str(report))
    return report


def source_route_support(height, water, sources, geom):
    """Return the exact D8 dependency stencil of source-to-water input paths.

    Each step depends only on the center and its eight neighbors, their heights
    and the fixed metric. Holding this one-cell stencil makes the same receiver
    choice invariant, including tie ordering. A sheet edge is not receiving
    water. Already unresolved paths are reported, not silently certified.
    """
    import cearoi_erosion_v4 as E4
    from scipy import ndimage as nd
    H,W=height.shape
    if water.shape!=height.shape or sources.shape!=height.shape:
        raise ValueError('Route source registration')
    edge=np.zeros((H,W),bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
    metric=[np.ascontiguousarray(geom[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    recv,dist=E4.steepest_receivers(np.asarray(height,np.float64).ravel(),water|edge,*metric,H,W,False)
    del dist,metric
    support=np.zeros(H*W,bool);records=[];unresolved=0
    for source in np.flatnonzero(sources & ~water):
        current=int(source);path=[]
        for _ in range(H*W):
            path.append(current)
            if water.flat[current]:
                support[path]=True
                records.append(dict(source_index=int(source),terminal_index=current,path_cells=len(path)))
                break
            nxt=int(recv[current])
            if nxt<0:unresolved+=1;break
            current=nxt
        else:raise ValueError('Input route failed to terminate')
    path_cells=int(support.sum())
    support=nd.binary_dilation(support.reshape(H,W),structure=np.ones((3,3),bool))
    return support,dict(connected_sources=len(records),unresolved_sources=unresolved,
        path_cells=path_cells,dependency_cells=int(support.sum()),routes=records,
        rule='Exact incoming D8 route plus eight-neighbor receiver dependency; bind before operations')


def bind_native_routes(native, field, window, height, slug, origin=(0,0)):
    """Opt-in whole-sheet binding; callers include the support in operation locks."""
    import cearoi_s12_sheet_geom_v1 as SG
    if tuple(origin)!=(0,0) or height.shape!=field['source_cls'].shape:
        raise ValueError('Prescribed route ownership requires full-sheet input support')
    H,W=height.shape;geometry=SG.sheet_geom(slug,H,W)
    geom=geometry.geom_grid(np.arange(H),np.arange(W))
    sources=field['source_valley_active'][window]|field['outlets'][window]
    support,report=source_route_support(height,native['water'],sources,geom)
    native['route_support']=support;native['route_report']=report
    native['held']=native['held']|support
    return native




def nested_source_support(native, native_geometry, cut_global_yx):
    """Retain complete nested upstream closure and the unchanged parent context.

    This prepares constraints, never fine morphology. ALL terrain subclasses
    still require 6-12 varied qualified GIS/image references and real pre/post
    comparison. A native closure does not certify fine-grid drainage.
    """
    from numba import njit
    import cearoi_erosion_v4 as E
    import cearoi_route_v3 as R
    z=np.asarray(native['height']); basin=np.asarray(native['basin'])
    if z.ndim!=2 or basin.shape!=z.shape or basin.dtype.kind!='b':
        raise ValueError('Native basin registration')
    h,w=z.shape;oy,ox=map(int,native['origin_yx'])
    cy,cx=np.asarray(cut_global_yx,dtype=int)-[oy,ox]
    if not (0<=cy<h and 0<=cx<w and basin[cy,cx]):
        raise ValueError('Nested cut outside parent basin')
    geom=native_geometry.geom_grid(np.arange(h)+oy,np.arange(w)+ox)
    recv,_=njit(cache=False)(E.steepest_receivers.py_func)(
        z.astype(float).ravel(),np.zeros(z.size,bool),
        *[geom[k].ravel() for k in ('gyy','gxy','gyx','gxx')],h,w,False)
    order,acyclic=njit(cache=False)(R.kahn_order.py_func)(recv,np.ones(z.size,bool))
    if not acyclic:raise ValueError('Native receiver cycle')
    bf=basin.ravel();ids=np.flatnonzero(bf);parent_cut=int(native['cut_yx'][0]*w+native['cut_yx'][1])
    links=np.flatnonzero(recv>=0)
    if np.any((~bf[links])&bf[recv[links]]):raise ValueError('Unknown parent inflow')
    if np.any(recv[ids]<0) or not np.array_equal(ids[~bf[recv[ids]]],[parent_cut]):
        raise ValueError('Parent closure differs from saved proof')
    cut=int(cy*w+cx);selected=np.zeros(z.size,bool);selected[cut]=True
    for i in order[::-1]:
        q=recv[i]
        if bf[i] and q>=0 and selected[q]:selected[i]=True
    own=np.flatnonzero(selected)
    if not np.array_equal(own[~selected[recv[own]]],[cut]):
        raise ValueError('Nested closure has another exit')
    path=[];i=cut
    while i!=parent_cut:
        if i in path or not bf[i]:raise ValueError('Broken parent continuation')
        path.append(i);i=int(recv[i])
    path.append(parent_cut)
    result={k:np.array(v,copy=True) for k,v in native.items()}
    result['basin']=selected.reshape(z.shape);result['cut_yx']=np.array([cy,cx])
    return result,dict(native_basin_cells=int(selected.sum()),
        area_km2=float(geom['area_km2'].ravel()[selected].sum()),
        cut_yx=[int(cy+oy),int(cx+ox)],
        unchanged_path_to_parent_cut_yx=[[int(i//w+oy),int(i%w+ox)] for i in path],
        source_parent_basin_cells=int(basin.sum()),
        unchanged_arrays=[k for k in native if k not in ('basin','cut_yx')],
        status='NESTED_NATIVE_CLOSURE_NOT_FINE_TERRAIN')

def plan_fine_frame(native_geometry, bounds_yxyx, max_step_km, max_cells):
    """Cover native cell footprints with the existing metric LatLonSheet frame.

    Maximum physical cardinal spacing is bounded across the full latitude range.
    This grid plan is not a claim of acquired or synthesized fine detail.
    """
    import cearoi_metric_v1 as M
    if not np.isfinite(max_step_km) or max_step_km<=0 or int(max_cells)!=max_cells or max_cells<1:
        raise ValueError('Invalid physical spacing/cell budget')
    y0,y1,x0,x1=map(int,bounds_yxyx)
    if not (0<=y0<y1<=native_geometry.frame_shape[0] and 0<=x0<x1<=native_geometry.frame_shape[1]):
        raise ValueError('Native source bounds outside frame')
    if native_geometry.kind!='affine':
        raise ValueError('Polar fine-source preparation requires separate qualification')
    lat,lon=native_geometry.latlon(np.array([y0-.5,y0-.5,y1-.5,y1-.5]),np.array([x0-.5,x1-.5,x0-.5,x1-.5]))
    centre=float(lon[0]);lon=centre+(lon-centre+180)%360-180
    if np.ptp(lon)>=180 or max(abs(lat))>=89:
        raise ValueError('Ambiguous wrap or near-polar frame')
    dlat=float(max_step_km/M.KM_PER_DEG)
    h=int(np.ceil(np.ptp(lat)/dlat));north=float(lat.max());south=north-h*dlat
    nearest=0. if south<=0<=north else min(abs(south),abs(north))
    dlon=float(max_step_km/(M.KM_PER_DEG*np.cos(np.radians(nearest))))
    w=int(np.ceil(np.ptp(lon)/dlon))
    if h*w>max_cells:raise ValueError('Complete fine support exceeds approved cell budget')
    return dict(H=h,W=w,lat_n=north,lon_w=float(lon.min()),dlat_deg=dlat,dlon_deg=dlon,
                max_cardinal_step_km=float(max_step_km),cell_budget=int(max_cells),
                source_bounds_yxyx=[y0,y1,x0,x1],role='PREPARED_SOURCE_SUPPORT_NOT_FINE_TERRAIN')


def prepare_fine_support(native, native_geometry, frame, expected_class, expected_district, chunk_rows=96, *, basin_ownership="contained"):
    """Prepare a baseline and conservative immutable masks; never shape terrain.

    ALL families/subclasses require 6-12 qualified varied fine Earth references
    and actual pre/post comparisons before terrain admission. Interpolation is
    explicitly not their seed, not fine detail, and not a solver-support proof.
    Fine cell ownership conservatively includes every native cell intersected by
    its native-axis bounding box. Unknown exterior is held, never extrapolated.
    """
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as SG
    if basin_ownership not in ('contained','touch'):
        raise ValueError('Unknown fine basin ownership')
    # ALL terrain families need 6-12 qualified fine GIS/image references.
    # Touch-mode repairs only sampling ownership; caller must bind explicit
    # authorized extra cells and verify source continuity and terminal guards.
    height=np.asarray(native['height']);ph,pw=height.shape
    required=('basin','held','water','source_cls','district','minimum')
    if any(np.asarray(native[k]).shape!=height.shape for k in required) or not np.isfinite(height).all():
        raise ValueError('Native source registration/nonfinite height')
    if any(native[k].dtype.kind!='b' for k in ('basin','held','water')):
        raise ValueError('Native masks must be boolean')
    if not 1<=chunk_rows<=512:raise ValueError('Bounded row chunk required')
    h,w=int(frame['H']),int(frame['W'])
    if h*w>frame['cell_budget']:raise ValueError('Fine allocation exceeds contract')
    fine=SG.sheet_geom(native_geometry.slug,frame=frame)
    oy,ox=map(int,native['origin_yx']);cols=np.arange(w)[None,:]
    result={'baseline_m':np.full((h,w),np.nan,np.float32),
            'minimum_m':np.full((h,w),-np.inf,np.float32)}
    result.update({k:np.zeros((h,w),bool) for k in ('valid','basin_touch','editable','source_protected','water')})
    represented=np.zeros(height.shape,bool);roundtrip=0.;step_min=np.inf;step_max=0.
    for row0 in range(0,h,chunk_rows):
        rows=np.arange(row0,min(h,row0+chunk_rows))[:,None];sl=np.s_[row0:row0+len(rows),:]
        lat,lon=fine.latlon(rows,cols);y,x=native_geometry.inverse(lat,lon)
        backlat,backlon=native_geometry.latlon(y,x)
        roundtrip=max(roundtrip,float(np.max(abs(backlat-lat))),float(np.max(abs((backlon-lon+180)%360-180))))
        y=y-oy;x=x-ox;yl=np.full(y.shape,np.inf);yh=-yl;xl=yl.copy();xh=yh.copy()
        for dy,dx in ((-.5,-.5),(-.5,.5),(.5,-.5),(.5,.5)):
            la,lo=fine.latlon(rows+dy,cols+dx);ny,nx=native_geometry.inverse(la,lo)
            yl=np.minimum(yl,ny-oy);yh=np.maximum(yh,ny-oy)
            xl=np.minimum(xl,nx-ox);xh=np.maximum(xh,nx-ox)
        valid=(yl>=0)&(yh<=ph-1)&(xl>=0)&(xh<=pw-1)
        iy0=np.floor(yl+.5).astype(int);iy1=np.floor(yh+.5).astype(int)
        ix0=np.floor(xl+.5).astype(int);ix1=np.floor(xh+.5).astype(int)
        if np.any((iy1-iy0>1)|(ix1-ix0>1)):
            raise ValueError('Fine footprint spans too many native cells for this adapter')
        touch=np.zeros(y.shape,bool);eligible=valid.copy();protected=~valid;water=np.zeros(y.shape,bool)
        minimum=np.full(y.shape,-np.inf)
        for iy,ix in ((iy0,ix0),(iy0,ix1),(iy1,ix0),(iy1,ix1)):
            yy=np.clip(iy,0,ph-1);xx=np.clip(ix,0,pw-1)
            touched=valid&native['basin'][yy,xx];touch|=touched
            protected|=valid&native['held'][yy,xx];water|=valid&native['water'][yy,xx]
            eligible&=((native['basin'][yy,xx] if basin_ownership=='contained' else True) & ~native['held'][yy,xx] & ~native['water'][yy,xx]
                       & (native['source_cls'][yy,xx]==expected_class)&(native['district'][yy,xx]==expected_district))
            minimum=np.maximum(minimum,native['minimum'][yy,xx])
            represented[yy[touched],xx[touched]]=True
        if basin_ownership=='touch':eligible&=touch
        # Outside samples are never used; constant NaN flags missing context.
        baseline=ndimage.map_coordinates(height.astype(np.float64),[y,x],order=1,mode='constant',cval=np.nan)
        baseline[~valid]=np.nan;minimum[~valid]=-np.inf
        for key,value in (('baseline_m',baseline),('minimum_m',minimum),('valid',valid),('basin_touch',touch),
                          ('editable',eligible),('source_protected',protected),('water',water)):
            result[key][sl]=value
        dy,dx=fine.nt.step_km(lat)
        step_min=min(step_min,float(np.min(dy)),float(np.min(dx)))
        step_max=max(step_max,float(np.max(dy)),float(np.max(dx)))
    if not np.array_equal(represented&native['basin'],native['basin']):
        raise ValueError('Fine coverage omitted native upstream cells')
    if step_max>frame['max_cardinal_step_km']*(1+1e-9) or roundtrip>1e-8:
        raise ValueError('Fine metric or registration qualification failed')
    result['held']=~result['editable']
    edge=bool(result['basin_touch'][[0,-1],:].any() or result['basin_touch'][:,[0,-1]].any())
    if edge:raise ValueError('Complete basin reaches fine frame edge')
    report=dict(status='PREPARED_SOURCE_SUPPORT_NOT_SHAPING_ADMISSION',frame=frame,
                complete_native_basin_cells=int(native['basin'].sum()),represented_native_basin_cells=int(represented.sum()),
                fine_counts={k:int(result[k].sum()) for k in ('valid','basin_touch','editable','held','source_protected','water')},
                cardinal_step_km_min_max=[step_min,step_max],roundtrip_error_degrees=roundtrip,
                baseline_below_floor_cells=int(np.sum(result['valid']&(result['baseline_m']<result['minimum_m']))),
                source_basin_touches_frame=edge,retained_array_bytes=sum(v.nbytes for v in result.values()),
                limitations=['interpolated coarse baseline has no new physical detail','fine routing and receiving interface unproven',
                             'conservative ownership at native-cell boundaries','comparison collar is not a solver-support proof'])
    if basin_ownership=='touch':
        report.update(basin_ownership='touch',limitation='Only native basin containment relaxed; all intersected class/district/water/protection checks retained. Caller scope and fine topology still required.')
    return result,report



_TRANSFER_KERNELS = None


def raw_drainage_transfer(height, valid, metric):
    """Return every cell's raw D8 terminal, without filling or outlet invention.

    Heights are metres and geometry vectors are kilometres, as in E4. Terminal
    indices are local sample identities, NOT receiving-water identities. The
    full valid frame is analysed, including immutable context and every possible
    boundary inflow sample. This is a discrete topological diagnostic only.
    """
    global _TRANSFER_KERNELS
    from scipy.ndimage import binary_erosion
    if _TRANSFER_KERNELS is None:
        from numba import njit
        import cearoi_erosion_v4 as erosion
        import cearoi_route_v3 as route
        _TRANSFER_KERNELS = tuple(njit(cache=False)(f.py_func) for f in
                                 (erosion.steepest_receivers, route.kahn_order, route.destinations))
    z = np.asarray(height)
    domain = np.asarray(valid)
    if z.ndim != 2 or domain.shape != z.shape or domain.dtype.kind != 'b' or not domain.any():
        raise ValueError('Transfer registration/domain')
    if not np.isfinite(z[domain]).all():
        raise ValueError('Transfer requires finite valid heights')
    vectors = []
    for name in ('gyy', 'gxy', 'gyx', 'gxx'):
        a = np.asarray(metric[name])
        if a.shape != z.shape or not np.isfinite(a[domain]).all():
            raise ValueError('Transfer metric registration: ' + name)
        vectors.append(np.ascontiguousarray(a, dtype=np.float32).ravel())
    determinant = vectors[0] * vectors[3] - vectors[1] * vectors[2]
    if np.any(determinant[domain.ravel()] == 0):
        raise ValueError('Degenerate transfer geometry')
    h, w = z.shape
    receivers, _ = _TRANSFER_KERNELS[0](
        np.where(domain, z, np.inf).astype(np.float64).ravel(),
        (~domain).ravel(), *vectors, h, w, False)
    links = domain.ravel() & (receivers >= 0)
    if not domain.ravel()[receivers[links]].all():
        raise ValueError('Raw path leaves valid support through an unknown sample')
    order, acyclic = _TRANSFER_KERNELS[1](receivers, domain.ravel())
    if not acyclic or len(order) != int(domain.sum()):
        raise ValueError('Cyclic or incomplete transfer graph')
    terminals = _TRANSFER_KERNELS[2](order, receivers, (~domain).ravel())
    if np.any(terminals[domain.ravel()] < 0):
        raise ValueError('Unresolved discrete terminal')
    edge = domain & ~binary_erosion(domain, np.ones((3, 3), bool), border_value=0)
    return dict(receivers=receivers.reshape(z.shape), terminals=terminals.reshape(z.shape), edge=edge)


def prepare_transfer_guard(height, valid, editable, metric, retained_terminal):
    """Freeze other terminal domains and one receiver stencil around them.

    The original complete domain remains present. No unknown terminal becomes
    water and no exterior flux is estimated. Only edits with an independently
    qualified continuation at retained_terminal can use the returned mask.
    """
    from scipy.ndimage import binary_dilation
    if np.asarray(editable).dtype.kind != 'b' or editable.shape != height.shape:
        raise ValueError('Editable mask registration/type')
    if np.any(editable & ~valid):
        raise ValueError('Editable cells outside source support')
    if isinstance(retained_terminal, bool) or not isinstance(retained_terminal, (int, np.integer)):
        raise ValueError('Explicit terminal sample index required')
    if not 0 <= retained_terminal < height.size or not valid.ravel()[retained_terminal]:
        raise ValueError('Terminal outside valid source')
    before = raw_drainage_transfer(height, valid, metric)
    if before['receivers'].ravel()[retained_terminal] >= 0:
        raise ValueError('Requested sample is not a terminal')
    if not before['edge'].ravel()[retained_terminal]:
        raise ValueError('Retained continuation must start at a censored boundary, not an internal pit')
    other = valid & (before['terminals'] != retained_terminal)
    # One Chebyshev-neighbour stencil protects slopes/receivers at an immutable
    # boundary. This is the actual D8 stencil, not a guessed kilometre halo.
    guard = binary_dilation(other | before['edge'], np.ones((3, 3), bool))
    allowed = editable & ~guard & (before['terminals'] == retained_terminal)
    return allowed, before, dict(
        status='DISCRETE_TRANSFER_GUARD_NOT_EXTERNAL_COUPLING',
        original_editable_cells=int(editable.sum()), allowed_cells=int(allowed.sum()),
        held_other_terminal_cells=int((editable & other).sum()),
        held_stencil_cells=int((editable & ~other & guard).sum()),
        full_valid_cells=int(valid.sum()), boundary_samples=int(before['edge'].sum()),
        retained_terminal=int(retained_terminal), stencil_radius_cells=1,
        limitations=['No water identity assigned to any terminal.',
                     'External continuation and shaping support require independent evidence.',
                     'Does not provide upstream area for an erosion or sediment solver.'])



def prepare_all_transfer_guards(height, valid, editable, metric, *, retained_support=None):
    """Keep all existing terminal domains, with exact D8 interface stencils.

    No geography is reclassified and no receiving water invented. ALL terrain
    subclasses retain the 6-12 fine-GIS/image pre/post comparison requirement.
    The resulting masks prepare ownership, not a carving or fidelity admission.
    """
    from scipy.ndimage import binary_dilation, label
    if editable.shape!=valid.shape or editable.dtype.kind!='b' or np.any(editable&~valid):
        raise ValueError('Editable transfer registration')
    before=raw_drainage_transfer(height,valid,metric)
    t=before['terminals'];h,w=t.shape;interface=np.zeros(t.shape,bool)
    for dy,dx in ((0,1),(1,-1),(1,0),(1,1)):
        y0=max(0,-dy);y1=min(h,h-dy);x0=max(0,-dx);x1=min(w,w-dx)
        a=np.s_[y0:y1,x0:x1];b=np.s_[y0+dy:y1+dy,x0+dx:x1+dx]
        different=valid[a]&valid[b]&(t[a]!=t[b]);interface[a]|=different;interface[b]|=different
    guard=interface|binary_dilation(before['edge'],np.ones((3,3),bool))
    allowed=editable&~guard;groups=[]
    if retained_support is not None:
        # ALL terrain subclasses retain 6-12 qualified GIS/image comparisons.
        # An approved edge extension must connect to existing support rather
        # than release isolated slivers along unrelated held boundaries.
        anchors=np.asarray(retained_support)
        if anchors.shape!=valid.shape or anchors.dtype.kind!='b' or not anchors.any() or np.any(anchors&~allowed):
            raise ValueError('Retained support must survive the terminal guards')
        lab,_=label(allowed,np.ones((3,3),bool));keep=np.unique(lab[anchors]);allowed&=np.isin(lab,keep)

    for terminal in np.unique(t[editable]):
        original=editable&(t==terminal);active=allowed&(t==terminal)
        if not before['edge'].ravel()[terminal]:raise ValueError('Internal baseline pit requires a separate disposition')
        groups.append(dict(terminal=int(terminal),original_cells=int(original.sum()),allowed_cells=int(active.sum()),
            components=int(label(active,np.ones((3,3),bool))[1])))
    if not allowed.any():raise ValueError('No guarded source ownership')
    return allowed,before,dict(status='ALL_BASELINE_TERMINALS_RETAINED_NOT_ADMISSION',groups=groups,
        original_editable_cells=int(editable.sum()),allowed_cells=int(allowed.sum()),
        held_interface_cells=int((editable&guard).sum()),stencil_radius_cells=1,
        limitations=['Fixed-neighbour dominance and per-cell terminal verification remain mandatory after fitting.',
                    'Context-edge identities do not assign receiving-water names or alter native geography.'])

def verify_drainage_transfer(before_height, after_height, valid, allowed, metric):
    """Require exact per-cell terminal transfer and immutable context.

    Equality of every source-to-terminal indicator preserves terminal discharge
    for arbitrary unchanged local runoff AND arbitrary boundary inflows, by
    linearity of accumulation. It does not preserve travel time, sediment,
    internal channel discharge, D-infinity flow, or real hydraulic behaviour.
    ALL terrain families still require 6-12 varied fine GIS references and
    actual pre/post fidelity review; a passing transfer check is not acceptance.
    """
    from scipy.ndimage import binary_dilation
    if before_height.shape != after_height.shape or allowed.shape != valid.shape:
        raise ValueError('Transfer comparison registration')
    if allowed.dtype.kind != 'b' or np.any(allowed & ~valid):
        raise ValueError('Transfer edit ownership')
    if not np.array_equal(before_height[~allowed], after_height[~allowed], equal_nan=True):
        raise ValueError('Changed immutable source or context')
    before = raw_drainage_transfer(before_height, valid, metric)
    guard = binary_dilation(before['edge'], np.ones((3, 3), bool))
    if np.any(allowed & guard):
        raise ValueError('Editable cells touch the boundary receiver stencil')
    after = raw_drainage_transfer(after_height, valid, metric)
    differences = valid & (before['terminals'] != after['terminals'])
    if differences.any():
        raise ValueError('Changed terminal transfer for %d samples' % int(differences.sum()))
    if not np.array_equal(before['receivers'][guard], after['receivers'][guard]):
        raise ValueError('Changed boundary receiver stencil')
    return dict(status='EXACT_DISCRETE_TRANSFER_PRESERVED', valid_cells=int(valid.sum()),
                compared_terminal_indicators=int(valid.sum()),
                boundary_inflow_samples=int(before['edge'].sum()),
                changed_height_cells=int(np.sum(valid & (before_height != after_height))),
                changed_internal_receivers=int(np.sum(valid & (before['receivers'] != after['receivers']))),
                terminal_changes=0, boundary_receiver_changes=0,
                scope='D8 terminal discharge for arbitrary unchanged local runoff and boundary forcing',
                exclusions=['external hydraulic coupling', 'travel time', 'sediment transport',
                            'internal discharge equality', 'receiving-water approval', 'terrain fidelity'])



_FEATURE_KERNELS = None


def complete_source_features(height, valid, eligible, metric, area_km2, minimum_area_km2):
    """Disjoint maximal complete upstream D8 trees inside source eligibility.

    Crop-edge cells remain possible inflows, not forced outlets. A feature is
    complete only if every upstream cell is eligible and none touches the valid
    frame edge. The outlet is a cut SECTION of a descending source tributary,
    not a water body or a certified perennial stream. No filling is performed.
    minimum_area_km2 is a declared inventory screen, not a naturalness gate.
    ALL terrain families still need 6-12 varied fine GIS/imagery examples before
    shaping and saved-output comparisons; a graph does not certify fidelity.
    """
    global _FEATURE_KERNELS
    from scipy.ndimage import find_objects
    from numba import njit
    if eligible.shape!=height.shape or eligible.dtype.kind!='b' or np.any(eligible&~valid):
        raise ValueError('Source feature eligibility registration')
    area=np.asarray(area_km2,dtype=np.float64)
    if area.shape!=height.shape or not np.isfinite(area[valid]).all() or np.any(area[valid]<=0):
        raise ValueError('Source feature physical areas')
    if not np.isfinite(minimum_area_km2) or minimum_area_km2<=0:
        raise ValueError('Explicit positive inventory area required')
    graph=raw_drainage_transfer(height,valid,metric)
    recv=graph['receivers'].ravel();order,ok=_TRANSFER_KERNELS[1](recv,valid.ravel())
    if not ok:raise ValueError('Source graph not acyclic')
    if _FEATURE_KERNELS is None:
        @njit(cache=False)
        def aggregate(order,recv,own,area):
            complete=own.copy();total=area.copy();degree=np.zeros(len(recv),np.int32)
            for i in order:
                j=recv[i]
                if j>=0:
                    complete[j]=complete[j] and complete[i]
                    total[j]+=total[i];degree[j]+=1
            return complete,total,degree
        @njit(cache=False)
        def partition(order,recv,candidates):
            labels=np.zeros(len(recv),np.int32);roots=np.empty(len(recv),np.int64);n=0
            for k in range(len(order)-1,-1,-1):
                i=order[k];j=recv[i]
                if j>=0 and labels[j]>0:labels[i]=labels[j]
                elif candidates[i]:
                    n+=1;labels[i]=n;roots[n-1]=i
            return labels,roots[:n]
        _FEATURE_KERNELS=(aggregate,partition)
    own=(eligible&~graph['edge']).ravel()
    complete,total,degree=_FEATURE_KERNELS[0](order,recv,own,np.where(valid,area,0).ravel())
    candidates=complete&(total>=minimum_area_km2)&(degree>=2)&(recv>=0)
    labels,roots=_FEATURE_KERNELS[1](order,recv,candidates)
    labelled=labels>0
    if not np.all(own[labelled]):raise ValueError('Incomplete source feature')
    counts=np.bincount(labels,minlength=len(roots)+1)
    areas=np.bincount(labels,weights=np.where(valid,area,0).ravel(),minlength=len(roots)+1)
    maxima=np.full(len(roots)+1,-np.inf);np.maximum.at(maxima,labels,height.ravel())
    boxes=find_objects(labels.reshape(height.shape));features=[];w=height.shape[1]
    for label_id,root in enumerate(roots,1):
        root=int(root);down=int(recv[root]);y,x=divmod(root,w);ys,xs=boxes[label_id-1]
        if not height.ravel()[down]<height.ravel()[root]:raise ValueError('Non-descending source exit')
        if labels[down]==label_id:raise ValueError('Feature exit remains internal')
        features.append(dict(label=label_id,outlet_yx=[y,x],receiver_yx=list(map(int,divmod(down,w))),
            cells=int(counts[label_id]),area_km2=float(areas[label_id]),bbox_yxyx=[ys.start,ys.stop,xs.start,xs.stop],
            outlet_height_m=float(height[y,x]),exit_drop_m=float(height.ravel()[root]-height.ravel()[down]),
            relief_above_outlet_m=float(maxima[label_id]-height[y,x]),
            complete_upstream_eligible=True,frame_inflow_ancestors=0))
    result=dict(status='COMPLETE_DISCRETE_SOURCE_FEATURES_NOT_NATURAL_CHANNEL_CERTIFICATION',
        minimum_area_km2=float(minimum_area_km2),eligible_cells=int(eligible.sum()),covered_cells=int(labelled.sum()),
        raw_eligible_pits=int(np.sum(eligible.ravel()&(recv<0))),features=features,
        edge_policy='unforced possible inflows; reject any edge ancestor',
        limitations=['D8 quantizes direction; source resolution affects topology.',
        'All physical source features and human-work contamination still require imagery/landform review.',
        'Complete in this raw sampled graph, not a surveyed watershed or water-body ruling.'])
    return labels.reshape(height.shape),graph,result


def plan_retained_grid_ownership(retained_frame, outside_frame, max_total_cells):
    """Geometry-only ownership of two registered lat/lon rasters.

    ALL terrain subclasses still start/finish with 6-12 varied qualified fine
    GIS/imagery examples. This is neither source fidelity nor bank coverage.
    Keep retained cell coordinates/data exact; fractional outside cells own
    only area beyond the retained footprint. Do not use ownership fractions
    as routing weights: hydraulic coupling requires a separate proof.
    """
    import cearoi_metric_v1 as metric
    def frame(f):
        h,w=f['H'],f['W']
        if type(h) is not int or type(w) is not int or min(h,w)<1:raise ValueError('Invalid frame dimensions')
        north,west,dy,dx=[float(f[k]) for k in ('lat_n','lon_w','dlat_deg','dlon_deg')]
        south,east=north-h*dy,west+w*dx
        if not np.isfinite([north,west,dy,dx,south,east]).all() or min(dy,dx)<=0:raise ValueError('Invalid registered frame')
        if south<=-89 or north>=89 or east-west>=180:raise ValueError('Polar/wrap mosaic requires another registered representation')
        return h,w,north,south,west,east,dy,dx
    rh,rw,rn,rs,rx0,rx1,rdy,rdx=frame(retained_frame)
    h,w,n,s,x0,x1,dy,dx=frame(outside_frame)
    if type(max_total_cells) is not int or max_total_cells<1 or rh*rw+h*w>max_total_cells:
        raise ValueError('Total registered frame cells exceed approved budget')
    top=n-np.arange(h)*dy;bottom=top-dy;left=x0+np.arange(w)*dx;right=left+dx
    strip=np.sin(np.radians(top))-np.sin(np.radians(bottom))
    lo=np.maximum(bottom,rs);hi=np.minimum(top,rn)
    covered_strip=np.where(hi>lo,np.sin(np.radians(hi))-np.sin(np.radians(lo)),0.)
    covered_lon=np.maximum(0.,np.minimum(right,rx1)-np.maximum(left,rx0))
    row=np.clip(covered_strip/strip,0.,1.);col=np.clip(covered_lon/dx,0.,1.)
    radius=metric.KM_PER_DEG*180./np.pi
    outside_area=radius**2*(np.sin(np.radians(n))-np.sin(np.radians(s)))*np.radians(x1-x0)
    retained_area=radius**2*(np.sin(np.radians(rn))-np.sin(np.radians(rs)))*np.radians(rx1-rx0)
    overlap_separable=radius**2*float(covered_strip.sum())*np.radians(float(covered_lon.sum()))
    ilat=max(0.,np.sin(np.radians(min(n,rn)))-np.sin(np.radians(max(s,rs))))
    ilon=max(0.,min(x1,rx1)-max(x0,rx0))
    overlap_box=radius**2*ilat*np.radians(ilon)
    if not np.isclose(overlap_separable,overlap_box,rtol=2e-10,atol=1e-8):raise ValueError('Registered overlap area mismatch')
    full=int(np.sum(row>=1.-1e-10))*int(np.sum(col>=1.-1e-10))
    partial=int(np.sum(row>1e-10))*int(np.sum(col>1e-10))-full
    metadata=dict(status='REGISTERED_GEOMETRY_ONLY_NOT_HYDRAULIC_ADMISSION',retained_frame=dict(retained_frame),outside_frame=dict(outside_frame),
        total_allocated_frame_cells=rh*rw+h*w,retained_cells=rh*rw,outside_cells=h*w,fully_covered_outside_cells=full,partly_owned_interface_cells=partial,
        retained_area_km2=retained_area,outside_frame_area_km2=outside_area,overlap_area_km2=overlap_separable,
        outside_owned_area_km2=outside_area-overlap_separable,union_area_km2=retained_area+outside_area-overlap_box,
        ownership_rule='retained cell footprints own their full area; outside ownership = 1 - row_overlap[:,None]*col_overlap[None,:]',
        retained_coordinates_changed=False,retained_values_resampled=False,hydraulic_coupling_qualified=False,fitting_coupling_qualified=False,
        limitations=['Cell overlap ownership is not a river bank boundary or routing fraction.',
        'Partial-cell geometry, bidirectional dependencies, positive-flow conservation and joint fitting must be qualified before terrain.',
        'No new extent, subclass, field or production release is inferred.'])
    return dict(outside_row_retained_fraction=row,outside_col_retained_fraction=col),metadata


def plan_anchored_fine_frame(native_geometry, bounds_yxyx, max_step_km,
                             max_cells, anchor_latlon):
    """One affine fine grid covering the bounds with a physical anchor centre.

    ALL terrain subclasses retain the 6-12 varied fine GIS/imagery pre/post
    contract. This is coordinate planning, not bank coverage or fine terrain.
    Keep the pilot immutable as evidence; no old terrain resampling occurs.
    An anchor is a geographic point, not an invented lake or forced river sink.
    """
    import cearoi_metric_v1 as M
    import cearoi_s12_sheet_geom_v3 as G
    frame=plan_fine_frame(native_geometry,bounds_yxyx,max_step_km,max_cells)
    lat,lon=map(float,anchor_latlon)
    if not np.isfinite([lat,lon]).all():raise ValueError('Finite physical anchor required')
    y0,y1,x0,x1=map(int,bounds_yxyx)
    yy=np.array([y0-.5,y0-.5,y1-.5,y1-.5])
    xx=np.array([x0-.5,x1-.5,x0-.5,x1-.5])
    la,lo=native_geometry.latlon(yy,xx)
    west=float(frame['lon_w']);lo=west+(lo-west+180)%360-180
    lon=west+(lon-west+180)%360-180
    north,south,east=float(la.max()),float(la.min()),float(lo.max())
    if not (south<=lat<=north and west<=lon<=east):
        raise ValueError('Physical anchor outside requested footprint')
    # 1 ppm below the requested maximum: numerical margin, not a coarser grid.
    sampling_step=max_step_km*(1.-1e-6)
    dy=float(sampling_step/M.KM_PER_DEG)
    # Origin alignment can add less than one row at either end. Bound the
    # complete resulting footprint, not only the old frame's centre latitude.
    lower,upper=south-dy,north+dy
    if max(abs(lower),abs(upper))>=89:raise ValueError('Near-polar anchored frame')
    closest=0. if lower<=0<=upper else min(abs(lower),abs(upper))
    dx=float(sampling_step/(M.KM_PER_DEG*np.cos(np.radians(closest))))
    iy=int(np.ceil((north-lat)/dy-.5))
    ix=int(np.ceil((lon-west)/dx-.5))
    top=lat+(iy+.5)*dy;left=lon-(ix+.5)*dx
    h=int(np.ceil((top-south)/dy));w=int(np.ceil((east-left)/dx))
    if min(h,w)<=0 or h*w>max_cells:raise ValueError('Anchored frame exceeds total cell allowance')
    frame.update(H=h,W=w,lat_n=top,lon_w=left,dlat_deg=dy,dlon_deg=dx,
                 anchor_latlon=[lat,lon],anchor_yx=[iy,ix],
                 role='ANCHORED_SINGLE_GRID_PLAN_NOT_TERRAIN_ADMISSION')
    g=G.sheet_geom(native_geometry.slug,frame=frame)
    ay,ax=g.inverse(lat,lon);backlat,backlon=g.latlon(iy,ix)
    fy,fx=g.inverse(la,lo)
    if max(abs(float(ay)-iy),abs(float(ax)-ix))>1e-7:
        raise ValueError('Anchor not at retained cell centre')
    if np.min(fy)<-.5-1e-7 or np.max(fy)>h-.5+1e-7 or np.min(fx)<-.5-1e-7 or np.max(fx)>w-.5+1e-7:
        raise ValueError('Anchored grid lost native footprint coverage')
    m=g.geom_grid(np.array([0,h-1]),np.array([0,w-1]))
    maximum=float(max(np.hypot(m['gyy'],m['gxy']).max(),np.hypot(m['gyx'],m['gxx']).max()))
    if maximum>max_step_km*(1+1e-9):raise ValueError('Anchored grid exceeds physical spacing')
    return frame,dict(status='ANCHORED_GRID_GEOMETRY_PASS',maximum_cardinal_step_m=maximum*1000,
        anchor_error_degrees=max(abs(float(backlat)-lat),abs((float(backlon)-lon+180)%360-180)),
        total_frame_cells=h*w,original_pilot_arrays_sampled=False,
        limitations=['Footprint coverage is not complete geomorphic bank support.',
                     'Actual editable extent, reference fidelity, receiving continuation and fit remain gated.'])


_REACH_CONTEXT_KERNELS = None

def complete_source_reach_context(receivers, valid, eligible, course_yx, spacing_m):
    """Longest reviewed-course segment with complete lateral contributing land.

    ALL terrain families require 6-12 varied fine GIS/imagery examples before
    shaping and after final readback. This graph inventory identifies a new
    review field, not natural-bank acceptance or a target coverage mask.
    Mainstem inflow/outflow remain explicit open section dependencies. The
    one-cell read collar is numerical support, never a chosen valley width.
    """
    global _REACH_CONTEXT_KERNELS
    from scipy import ndimage
    from numba import njit
    import cearoi_route_v3 as route
    r=np.asarray(receivers);v=np.asarray(valid);e=np.asarray(eligible);path=np.asarray(course_yx)
    if v.ndim!=2 or e.shape!=v.shape or r.shape!=v.shape or v.dtype.kind!='b' or e.dtype.kind!='b' or r.dtype.kind not in 'iu':
        raise ValueError('Registered source graph/eligibility required')
    if np.any(e&~v) or np.any((r < -1)|(r>=v.size)):raise ValueError('Source graph bounds')
    if path.ndim!=2 or path.shape[1]!=2 or len(path)<2 or path.dtype.kind not in 'iu':raise ValueError('Ordered source course required')
    h,w=v.shape
    send=np.flatnonzero(r.ravel()>=0);recv=r.ravel()[send]
    if np.any(~v.ravel()[send]) or np.any(~v.ravel()[recv]) or np.any(np.maximum(abs(send//w-recv//w),abs(send%w-recv%w))!=1):
        raise ValueError('Source graph must use valid D8 neighbours')
    if np.any(path<0) or np.any(path[:,0]>=h) or np.any(path[:,1]>=w):raise ValueError('Source course bounds')
    ids=np.ravel_multi_index(path.T,v.shape)
    if len(np.unique(ids))!=len(ids) or not v.ravel()[ids].all() or not np.array_equal(r.ravel()[ids[:-1]],ids[1:]):
        raise ValueError('Saved course does not follow supplied source graph')
    if not np.isfinite(spacing_m) or spacing_m<=0:raise ValueError('Physical source spacing')
    if _REACH_CONTEXT_KERNELS is None:
        @njit(cache=False)
        def lateral(order,recv,own,course_index):
            good=own.copy()
            for p in order:
                q=recv[p]
                if q>=0 and course_index[p]<0:good[q]=good[q] and good[p]
            labels=course_index.copy()
            for k in range(len(order)-1,-1,-1):
                p=order[k];q=recv[p]
                if labels[p]<0 and q>=0:labels[p]=labels[q]
            return good,labels
        _REACH_CONTEXT_KERNELS=(njit(cache=False)(route.kahn_order.py_func),lateral)
    order,ok=_REACH_CONTEXT_KERNELS[0](r.ravel(),v.ravel())
    if not ok:raise ValueError('Cyclic source graph')
    index=np.full(v.size,-1,np.int32);index[ids]=np.arange(len(ids),dtype=np.int32)
    own=ndimage.binary_erosion(e,structure=np.ones((3,3),bool),border_value=0)&v
    good,labels=_REACH_CONTEXT_KERNELS[1](order,r.ravel(),own.ravel(),index)
    flags=good[ids]
    distance=np.r_[0.,np.cumsum(np.hypot(np.diff(path[:,0]),np.diff(path[:,1]))*spacing_m)]
    boundaries=np.diff(np.r_[False,flags,False].astype(np.int8));starts=np.flatnonzero(boundaries==1);ends=np.flatnonzero(boundaries==-1)
    candidates=[(float(distance[b-1]-distance[a]),int(a),int(b)) for a,b in zip(starts,ends) if b-a>=2]
    if not candidates:raise ValueError('No supported continuous source-course reach')
    length,a,b=min(candidates,key=lambda t:(-t[0],t[1]))
    mask=((labels>=a)&(labels<b)).reshape(v.shape)
    if not np.all(own[mask]):raise ValueError('Lateral contributing context incomplete')
    rr=r.ravel();inside=mask.ravel();nodes=np.flatnonzero(v.ravel());has=rr[nodes]>=0
    p=nodes[has];q=rr[p]
    incoming=np.column_stack((p[~inside[p]&inside[q]],q[~inside[p]&inside[q]]))
    outgoing=np.column_stack((p[inside[p]&~inside[q]],q[inside[p]&~inside[q]]))
    expected_in=np.array([[ids[a-1],ids[a]]],dtype=np.int64) if a else np.empty((0,2),np.int64)
    expected_out=np.array([[ids[b-1],rr[ids[b-1]]]],dtype=np.int64) if rr[ids[b-1]]>=0 else np.empty((0,2),np.int64)
    if not np.array_equal(incoming,expected_in) or not np.array_equal(outgoing,expected_out):
        raise ValueError('Unexpected lateral or receiving dependency')
    if np.any(inside&(rr<0)):raise ValueError('Reach context contains a terminal')
    yy,xx=np.nonzero(mask);read=ndimage.binary_dilation(mask,structure=np.ones((3,3),bool))
    if not np.all(e[read]):raise ValueError('Reach context read support leaves approval')
    report=dict(status='SOURCE_REACH_CONTEXT_REQUIRES_GEOMORPHIC_AND_VISUAL_REVIEW',
        course_start_index=a,course_stop_index=b,course_nodes=b-a,length_m=length,
        context_cells=int(mask.sum()),context_area_km2=float(mask.sum()*spacing_m**2/1e6),
        context_bbox_yxyx=[int(yy.min()),int(yy.max()+1),int(xx.min()),int(xx.max()+1)],
        incoming_flat_edges=incoming.tolist(),outgoing_flat_edges=outgoing.tolist(),
        all_lateral_ancestors_eligible=True,one_cell_read_support_eligible=True,frame_inflow_ancestors=0,
        selection='Longest contiguous supported reach of the existing course; earliest upstream start breaks equal-length ties.',
        limitations=['Complete contributing context in the supplied sampled D8 graph; not surveyed bank/divide geometry or all-positive-Dinf proof.',
        'Conditioned source routing must be disclosed separately; original source elevations remain unchanged.',
        'Open mainstem entry and exit are obligations, not missing headwaters or certified terminal waters.',
        'Unselected reaches are not declared unsuitable; additional tributary ports can be qualified separately without generating all external headwaters.',
        'Visual/imagery review, actual target banks, longitudinal fit and source novelty remain required.'])
    return dict(context=mask,read_support=read,course_supported=flags,course=path[a:b].copy()),report
