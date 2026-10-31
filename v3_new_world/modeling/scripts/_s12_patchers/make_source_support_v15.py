"""Opt-in native downstream source semantics; no terrain equations changed.
REUSE CHECK: source support v14 already owns physical water identity migration
and verified source fields. Extend it with consumer validation instead of a new
adapter tree. See LP_DOWNSTREAM_PREFLIGHT_2026-10-30.md and interface receipt.
"""
import ast,hashlib,os
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
EXPECTED='cdde5ee3a5e856042d7fab06b31fa1f48db97c2ca2019f2d895ede4db01437ad'
APPEND=r'''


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
'''
def main():
    p=HERE/'l3_source_support_v14.py';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==EXPECTED
    original=raw.decode('utf8');body=original+APPEND;ast.parse(body)
    assert body[:-len(APPEND)]==original
    out=HERE/'l3_source_support_v15.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
