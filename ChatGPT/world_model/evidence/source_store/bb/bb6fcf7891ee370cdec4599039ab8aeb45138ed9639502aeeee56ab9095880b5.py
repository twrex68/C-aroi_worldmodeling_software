"""Read retained original pass record schemas without loading terrain arrays."""
import json
from prepare_carrand_region143_context_v3 import read,passed

for region,gv,av in ((121,2,3),(143,1,1)):
    g,gr=passed(f'carrand_fit_region_{region}_saddle_geometry_v{gv}')
    a,ar=passed(f'carrand_fit_region_{region}_saddles_applied_v{av}')
    v,vr=passed(f'carrand_fit_region_{region}_saddles_verified_v{av}')
    geo=read(g['result']['control']['path']);app=read(a['result']['control']['path']);proof=read(v['result']['control']['path'])
    print(json.dumps(dict(region=region,geometry=g['result']['control'],application=a['result']['control'],verification=v['result']['control'],
        verification_geometry=proof['inputs'].get('held_geometry'),
        verification_application=proof['inputs'].get('saddle_application'),
        native_bbox=geo['native_bbox'],shaped=geo['shaped'],
        records=[dict(global_label=r['global_label'],metadata=r['metadata'],fields=r['fields']) for r in geo['records']],
        applied=app['shaped_records'],geometry_bytes=geo['payload']['bytes'],application_bytes=app['payload']['bytes']),indent=2))
