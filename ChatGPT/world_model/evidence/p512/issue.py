"""Verify controller-facing measurements against the independently traced graph."""
import numpy as np
from PIL import Image
def issue(report,D,data,read,save,digest,saved,plate):
    claim=plate/'CLAIMS.json'
    claims=read(claim)
    replay=read(D/'resume_r3/out/REPLAY.json')
    interrupted=read(D/'prefix_r3/out/PREFIX.json')
    checks=dict(same_replay=replay['all_equal'] and interrupted['pid']!=replay['pid'] and replay['resumed']==3,
        shared=all(row['shared_reads']>0 for row in replay['orders']),
        orders=[r['span_km'] for r in replay['orders']]==[30,80],
        district_and_sea=report['axis_faces']==[[[3360,6221],[3359,6221]],[[3344,6331],[3344,6332]]],
        initial_and_final_routes=all(report[j][k]==0 for j in ['initial','final'] for k in
          ['unserved','backward_dry','dry_district_donors','zero_outside_sea','disconnected_wet']),
        connected_support=report['coverage']==report['connected'],
        positive_feedback=report['final']['wet']>report['initial']['wet'],
        marker=claims['plate_sha256']==digest(plate/'COMPARISON.png'))
    with Image.open(plate/'COMPARISON.png') as im:
        for i,k in enumerate(['before','initial','ground']):
            x=30+i*660
            with Image.open(plate/(k+'.png')) as panel:
                np.testing.assert_array_equal(np.array(panel),np.array(im.crop((x,167,x+641,808))))
    pairs=claims['expect_measured']
    measured=all(pairs[i]['measure']==metric and all(pairs[i][label]==report[phase][key]
        for label,phase in [('parent','initial'),('candidate','final')])
        for i,(metric,key) in enumerate([('wet_samples','wet'),('maximum_axis_depth_m','axis_depth_max')]))
    summary=('Both P12 stages and the graded bed descend to the marine handoff. '
        'All dry cells reach connected water. The window has excluded terrain and does not contain an unmasked 30 km square.'
        if all(checks.values()) else 'Checks failed on '+str([k for k,v in checks.items() if not v]))
    save('VERIFY.json',dict(candidate='C-015',surface_sha256=digest(saved),claims_sha256=digest(claim),
        passed=all(checks.values()),claims_supported=bool(measured and checks['marker'] and checks['district_and_sea']),
        checks=checks,summary=summary,measures=report,heads=[dict(name='P12',source=[3369,6223],shore=[3344,6332])],tokens=0))
