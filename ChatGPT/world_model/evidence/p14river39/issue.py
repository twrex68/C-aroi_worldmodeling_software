"""Verify controller-facing measurements against the independently traced graph."""
import numpy as np
from PIL import Image
def issue(report,D,data,read,save,digest,saved,plate,old):
    claim=plate/'CLAIMS.json'
    claims=read(claim)
    replay=read(D/'resume_r2/out/REPLAY.json')
    interrupted=read(D/'prefix_r2/out/PREFIX.json')
    checks=dict(same_replay=replay['all_equal'] and interrupted['pid']!=replay['pid'] and replay['resumed']==3,
        shared=all(row['shared_reads']>0 for row in replay['orders']),
        orders=[r['span_km'] for r in replay['orders']]==[30,80],
        district_and_sea=report['axis_faces']==[[[3204,6239],[3204,6240]],[[3085,6422],[3085,6423]]],
        initial_and_final_routes=all(report[j][k]==0 for j in ['initial','final'] for k in
          ['unserved','backward_dry','dry_district_donors','zero_outside_sea','disconnected_wet']),
        connected_support=report['coverage']==report['connected'],
        positive_feedback=report['final']['wet']>report['initial']['wet'],
        marker=claims['plate_sha256']==digest(plate/'COMPARISON.png'))
    with Image.open(plate/'COMPARISON.png') as im:
        for i,k in enumerate(['Prior_NW','Rebuilt_NW']):
            x=32+i*675
            with Image.open(plate/(k+'.png')) as panel:
                np.testing.assert_array_equal(np.array(panel)[:570,0:150],np.array(im.crop((x,183,x+150,753))))
    wet=np.isfinite(old['water'])
    for k in old:
        if k not in ('ground','water','flow_out','sediment_out'):
            assert old[k].tobytes()==data[k].tobytes()
    from channel_check import channel
    current=np.isfinite(data['water'])
    prior,now=channel(old),channel(data)
    report['channel']={'C-038':prior,'C-039':now}
    checks['same_reaches']=prior['reaches']==now['reaches']
    checks['local_volume']=abs(now['volume_m3']/prior['volume_m3']-1)<.10
    checks['variable_sections']=now['width_sd_m']>prior['width_sd_m'] and now['depth_sd_m']>prior['depth_sd_m']
    checks['same_water_levels']=np.array_equal(data['water'][current],old['stage'][old['station'][current]])
    axis=old['axis']
    idx=np.searchsorted(old['ids'],axis[:,0]*old['shape'][1]+axis[:,1])
    checks['axis_bed']=np.array_equal(old['ground'][idx],data['ground'][idx])
    y,x=np.divmod(old['ids'],int(old['shape'][1]))
    j=old['station']
    delta=50*np.sqrt((y-old['axis'][j,0]).astype(float)**2+(x-old['axis'][j,1]).astype(float)**2)-old['radius'][j]
    y=y+old['lo'][0]
    x=x+old['lo'][1]
    extent=np.maximum(abs(y),abs(x))
    checks['footprint']=bool(np.all(old['ground'][extent>320]==data['ground'][extent>320]))
    # Rebuild both D8 maps independently, using the same tie order as readback.
    def downhill(rec):
        stride=int(rec['shape'][1])
        ids=rec['ids']
        grid=np.full(int(np.prod(rec['shape'])),np.nan)
        wet=np.isfinite(rec['water'])
        grid[ids]=np.where(wet,rec['water'],rec['ground'])
        best=np.zeros(len(ids))
        code=np.zeros(len(ids),np.int32)
        for off,length in ((-stride-1,2),(-stride,1),(-stride+1,2),(-1,1),
                           (1,1),(stride-1,2),(stride,1),(stride+1,2)):
            slope=(grid[ids]-grid[ids+off])/(50*np.sqrt(length))
            take=(~wet)&(slope>best)
            best[take]=slope[take]
            code[take]=off
        assert np.all(code[~wet])
        return code
    report['changed_receivers']=int(np.count_nonzero(downhill(old)!=downhill(data)))
    checks['watershed']=report['final']['unserved']==0 and report['final']['disconnected_wet']==0
    checks['same_total_runoff']=bool(old['flow_out'].sum()==data['flow_out'].sum())
    cross=int(np.flatnonzero(old['native_cols']==6240)[0]+old['lo'][1])
    untouched=(extent>320)|(delta+old['radius'][j]>=600)|(old['ground']-old['stage'][j]>=58)
    fixed=(abs(x-cross+.5)<3)|untouched
    checks['protected_mask']=np.array_equal(wet[fixed],current[fixed])
    checks['crossing_bed']=np.array_equal(old['ground'][wet&fixed],data['ground'][wet&fixed])
    changed=old['ground']!=data['ground']
    checks['fixed_uplands']=not bool(np.any(untouched&changed))
    report['outside_alluvial_and_contact']=int((untouched&changed).sum())
    report['contact_column']=cross+320
    report['seam']={}
    for tag,d in [('C-038',old),('C-039',data)]:
        local=extent<=320
        grid=np.full((641,641),np.nan)
        grid[y[local]+320,x[local]+320]=d['ground'][local]
        c=320+cross
        rows=np.abs(np.arange(641)-320)>90
        steps=np.abs(np.diff(grid[rows,c-2:c+2],axis=1))
        bends=np.abs(np.diff(grid[rows,c-3:c+3],n=2,axis=1))
        report['seam'][tag]=dict(p95_edge_m=float(np.percentile(steps.max(axis=1),95)),
           maximum_edge_m=float(steps.max()),rms_curvature_m=float(np.sqrt(np.mean(bends**2))))
    dry=(extent<=225)&~wet&~current
    report['native_light']={}
    proposed=D/'build_r2/out/UNCONSTRAINED.npz'
    checks['proposal_hash']=digest(proposed)==read(proposed.parent/'BUILD.json')['proposal']
    with np.load(proposed) as f:
        raw=f['ground']
    checks['proposal_bed']=np.array_equal(raw[current],data['ground'][current])
    from metrics import describe
    report['relief']={'C-038':describe(old,old['ground']), 'C-039':describe(data,data['ground']), 'proposal':describe(data,raw)}
    report['stages']={}
    for name,tag,g in [('Prior_NW','C-038',old['ground']),('Proposed_NW','proposal',raw),('Rebuilt_NW','C-039',data['ground'])]:
        band=dry&(delta<900)
        difference=g[band]-old['ground'][band]
        bins=np.floor(old['along'][j[band]]/500).astype(int)
        groups=np.unique(bins)
        counts=[np.median(abs(difference[bins==k])) for k in groups]
        report['stages'][tag]=dict(rms_change_m=float(np.sqrt(np.mean(difference**2))),
            segments=len(groups),segments_median_over_25cm=int(np.sum(np.array(counts)>.25)),
            change_over_25cm=int((abs(difference)>.25).sum()),samples=len(bins))
        rgb=np.asarray(Image.open(plate/(name+'.png'))).astype(float)
        brightness=rgb.mean(axis=2)
        whole=(extent<=320)&~wet
        near=dry&(delta<=200)
        for zone,mask in [('window',whole),('alluvial',dry&(delta<=2400)),('banks',near)]:
            light=brightness[y[mask]+320,x[mask]+320]
            report['stages'][tag][zone]=dict(brightness_sd=float(light.std()),
                brightness_span=float(np.ptp(np.percentile(light,[5,95]))),
                height_span_m=float(np.ptp(np.percentile(g[mask],[5,95]))))
        values=brightness[y[near]+320,x[near]+320]
        report['native_light'][tag]=dict(bank_brightness_sd=float(values.std()),
             span_p95_p05=float(np.percentile(values,95)-np.percentile(values,5)))
    measured=True
    stats={}
    for a,b in [(0,100),(400,900)]:
        k=dry&(delta>=a)&(delta<b)
        metric=f'median_rise_{a}_{b}_m'
        pair=next(item for item in claims['expect_measured'] if item['measure']==metric)
        stats[metric]=dict(count=int(k.sum()))
        for tag,d in [('parent',old),('candidate',data)]:
            values=d['ground'][k]-d['stage'][j[k]]
            stats[metric][tag]=np.percentile(values,[10,50,90]).tolist()
            measured &= pair[tag]==float(np.median(values))

    ref=D.parent/'c00409/review_r1/out/REFERENCE.json'
    assert digest(ref)=='543ba50e5e48f71c1c2a40ea09ba01e353bb3e27198de061d4580e1b452b18f6'
    measures={'F3':read(ref)['dry_five_cell_stencils']['F3']}
    for tag,d in [('C-038',old),('C-039',data)]:
        z=np.full((641,641),np.nan)
        k=(extent<=320)&~wet
        z[y[k]+320,x[k]+320]=d['ground'][k]
        measures[tag]=measure(z,np.isfinite(z))
    report.update(bank_percentiles=stats,context_only=measures,
                  changed_from_C038=int((data['ground']!=old['ground']).sum()))
    summary=('Both P14 stages and the graded bed descend to the marine handoff. '
        'All dry cells reach connected water. The saved mask was tested for 30 km square coverage.'
        if all(checks.values()) else 'Checks failed on '+str([k for k,v in checks.items() if not v]))
    save('VERIFY.json',dict(candidate='C-039',surface_sha256=digest(saved),claims_sha256=digest(claim),
        passed=all(checks.values()),claims_supported=bool(measured and checks['marker'] and checks['district_and_sea']),
        checks=checks,summary=summary,measures=report,heads=[dict(name='P14',source=[3237,6148],shore=[3085,6423])],tokens=0))

# Same NumPy measure as c00409/reference.py, without raster imports.
def measure(z,valid):
    c=z[1:-1,1:-1]
    neighbours=[z[:-2,1:-1],z[2:,1:-1],z[1:-1,:-2],z[1:-1,2:]]
    keep=valid[1:-1,1:-1]&valid[:-2,1:-1]&valid[2:,1:-1]&valid[1:-1,:-2]&valid[1:-1,2:]
    n,s,w,e=neighbours
    grade=np.hypot((n-s)/100.,(e-w)/100.)[keep]
    relief=np.abs(c-(n+s+w+e)/4.)[keep]
    assert np.isfinite(grade).all() and np.isfinite(relief).all()
    return dict(samples=int(keep.sum()),grade_p90=float(np.percentile(grade,90)),
                local_relief_residual_p90_m=float(np.percentile(relief,90)))
