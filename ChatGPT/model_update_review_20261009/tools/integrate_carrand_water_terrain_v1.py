"""Bind approved lake and Falls controls for the actual combined reader."""
from pathlib import Path
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run

PROFILE=PKG/'profiles/carrand_water_terrain_integration_v1.json'

def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():
        assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    approval=load_json(ROOT/p['inputs']['approval']['path'])
    assert approval['approved']
    for name in ('carrand','wuran','osul','saral'):
        assert p['inputs'][name] in [r['control'] for r in approval['accepted_lakes']]
    record=dict(schema='carrand-water-terrain-v1',inputs=p['inputs'],
        reader=p['reader'],feature_ids={'1':'Carrand','2':'Wuran','3':'Osul','4':'Saral','5':'northern/Falls water','101-110':'BI01-BI10'},
        representation='Separate water/depth/solid fields. Exact named-lake cell masks and fine Falls islands; unknown terrain remains unsupported.',
        native_cell_interpretation='Nearest native cell; fine island footprints take precedence and must not overlap named lakes.',
        unresolved=['Saral physical course bed/width','estuary bed/tailwater','surrounding mainland','full production terrain chain'],
        approved_geometry=True,full_terrain_adopted=False,hydrology_computed=False)
    out=report.parent/'CARRAND_WATER_TERRAIN_v1.json';write_new_json(out,record)
    write_new_json(report,dict(passed=True,control={'path':out.relative_to(ROOT).as_posix(),**file_identity(out)},scope=record['representation']))

if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker))
