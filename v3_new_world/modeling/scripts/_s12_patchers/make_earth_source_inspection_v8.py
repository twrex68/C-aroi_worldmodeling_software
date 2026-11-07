"""Extend the retained source inspector with actual GIS adaptation readback.

REUSE CHECK: inspector v7 binds actual eligible DEM/imagery and fixed rendering;
Stage F v19 owns adaptation, F5 v4 owns supported band measurements, and the
saved structure inventory supplies complete internal raw tributaries. Extend
these exact assets. This is source-method evidence, not another terrain solver,
candidate, or a claim that a warped raster is qualified Cëaroi geography.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1]
parent=here/'_scratch/earth_source_inspection_20261031_v7.py'
raw=parent.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='2062d415d7b0497997f3dff2302838337e10932091f49e0c7f582c870f273c19'
addition=r'''

def inspect_adaptation():
    """Actual approved fine-GIS inputs, one branch-centred extraction each.

    This is an intermediate source-method check. ALL terrain families require
    6-12 qualified varied examples before shaping and saved-output comparisons.
    No reference is relabelled a final terrain or a novelty-qualified seed.
    """
    import os,time
    from scipy import ndimage
    import l3_plains_stage_v19 as F
    import cearoi_f5_metrics_v4 as M
    ap=argparse.ArgumentParser();ap.add_argument('--adaptation',required=True);ap.add_argument('--out',required=True)
    args=ap.parse_args();cfg_path=Path(args.adaptation);cfg=json.loads(cfg_path.read_text(encoding='utf-8-sig'))
    out=Path(args.out);out.mkdir();started=time.perf_counter()
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    inspection=Path(cfg['inspection']);structure=Path(cfg['structures'])
    assert digest(inspection)==cfg['inspection_sha256'] and digest(structure)==cfg['structures_sha256']
    ins=json.loads(inspection.read_text());inventory=json.loads(structure.read_text())
    assert digest(inspection.parent/'source_masks.npz')==ins['payload_sha256']
    assert digest(structure.parent/'structures.npz')==inventory['payload_sha256']
    assert len(ins['references'])==6 and cfg['approval_text']=='Approve these six reference selections'
    for plate in cfg['approved_plates']:assert digest(plate['path'])==plate['sha256']
    records=[];arrays={};plots=[]
    with np.load(inspection.parent/'source_masks.npz') as masks, np.load(structure.parent/'structures.npz') as graphs:
        for ref in ins['references']:
            ident=ref['spec']['id'];views=Path(ref['spec']['views']);receipt=json.loads((views/'READBACK.json').read_text())
            assert digest(views/'READBACK.json')==ref['view_receipt_sha256']
            assert digest(views/'views.npz')==receipt['payload_sha256']
            finekey=ref['spec']['key'].replace('_0.075','_0.03125')
            with np.load(views/'views.npz') as d:z=np.asarray(d[finekey],dtype=np.float64)
            assert z.shape==(576,576) and np.isfinite(z).all()
            # Both retained views cover the same 18 km AEQD frame. Pixel centres
            # are reconstructed from the saved registration, never half-shifted.
            origin=np.array([-9000.+31.25/2,9000.-31.25/2])
            yy,xx=np.indices(z.shape);east=origin[0]+xx*31.25;north=origin[1]-yy*31.25
            boxes=ref['spec']['include_boxes_km'];assert len(boxes)==1 and not ref['spec']['exclude_boxes_km']
            e0,n0,e1,n1=np.array(boxes[0])*1000
            eligible=(east>=e0)&(east<e1)&(north>=n0)&(north<n1)
            assert eligible.sum()==192**2
            centre=np.array([(e0+e1)/2,(n0+n1)/2])
            rcv=graphs[ident+'_receivers'];labels=graphs[ident+'_complete_tributary_labels']
            degree=np.bincount(rcv[rcv>=0],minlength=rcv.size).reshape(labels.shape)
            candidates=(labels>0)&(degree>=2)&masks[ident+'_eligible']
            cy,cx=np.nonzero(candidates);assert len(cy)>0
            coordinates=np.column_stack((-9000+(cx+.5)*75,9000-(cy+.5)*75))
            index=int(np.argmin(np.sum((coordinates-centre)**2,axis=1)))
            junction=coordinates[index];label=int(labels[cy[index],cx[index]])
            # Align one actual branching junction with the extraction centre.
            # This geometric normalization is NOT a novel-world assignment.
            # Hold the corners fixed, so the test changes geometry without
            # importing another region's geology or a random texture field.
            corners=np.array([[e0+150,n1-150],[e1-150,n1-150],
                              [e1-150,n0+150],[e0+150,n0+150]])
            sc=np.vstack((corners,junction))-origin;tc=np.vstack((corners,centre))-origin
            iy,ix=np.indices((72,72));xy=np.stack((e0+300+(ix+.5)*75,n1-300-(iy+.5)*75),axis=-1)-origin
            base=np.full((72,72),float(np.mean(z[eligible])),np.float64)
            relative,mapped,report=F.adapt_earth_feature(z,31.25,eligible,sc,tc,xy,base)
            # Separate geometry adaptation from the proposed plane replacement:
            # add back the fitted source plane for the geometry-only control.
            plane=np.asarray(report['source_plane_coefficients'])
            adapted=relative-base+mapped[...,0]*plane[0]+mapped[...,1]*plane[1]+plane[2]
            original=ndimage.map_coordinates(z,[-xy[...,1]/31.25,xy[...,0]/31.25],order=1,mode='constant',cval=np.nan,prefilter=False)
            assert np.isfinite(original).all()
            core=np.ones((72,72),bool);core[:16]=False;core[-16:]=False;core[:,:16]=False;core[:,-16:]=False
            # Radius=16 samples is the full truncate=4 sigma=4 stencil of the
            # 1.2 km quarter-wavelength band. No 10 km statistic on a 5.4 km crop.
            metrics={}
            for key,height in (('original',original),('geometry_only',adapted),('plane_replaced',relative)):
                band=M.band_rms(height,.075,((.3,1.2),),core)
                gy,gx=np.gradient(height,75.);slope=np.degrees(np.arctan(np.hypot(gy,gx)))
                metrics[key]=dict(supported_band_rms_m=band,slope_deg_p10_p50_p90=np.percentile(slope[core],[10,50,90]).tolist())
                arrays[ident+'_'+key]=height.astype(np.float32)
            arrays[ident+'_mapped_source_xy_m']=mapped
            rec=dict(id=ident,centre_latlon=ref['geometry']['centre_latlon'],source_key=finekey,
                source_payload_sha256=digest(views/'views.npz'),source_receipt_sha256=digest(views/'READBACK.json'),
                source_member_hashes=ref['geometry']['source_members'],imagery=ref['imagery'],
                eligible_box_km=boxes[0],comparison_extent_km=[5.4,5.4],sample_spacing_m=75.,
                source_view_spacing_m=31.25,branch_yx=[int(cy[index]),int(cx[index])],
                branch_label=label,complete_branch_cells=int(np.sum(labels==label)),
                junction_shift_m=float(np.linalg.norm(junction-centre)),source_controls_m=sc.tolist(),
                target_controls_m=tc.tolist(),adapter=report,metrics=metrics,
                limitations=['Raw source trees are topological, not surveyed channels.',
                             'Branch normalization is not a Cëaroi placement or a final no-copy proof.',
                             'Point-sampled transformed views are diagnostic; final antialiasing is not qualified.',
                             'Global/subcell warp injectivity and full feature joins remain open.',
                             'Plane-replaced control isolates the proposed datum/tilt operation; no target bed is adopted.'])
            records.append(rec);plots.append((ident,original,adapted,relative,rec))
    payload=out/'adapted_sources.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
    with np.load(payload) as d:
        for key,a in arrays.items():assert np.array_equal(d[key],a)
    # One contingency layout, six rows with complete matched 5.4 km test views.
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    page=Image.new('RGB',(1870,4200),'white');draw=ImageDraw.Draw(page)
    draw.text((20,12),'Actual GIS source-adaptation check | intermediate evidence, NOT a Cëaroi terrain candidate',font=font,fill='black')
    draw.text((20,47),'Each panel 5.4 x 5.4 km; 75 m samples; N up; light 315/45; vertical x2; shared shade [0,1]',font=small,fill='black')
    draw.text((20,77),'Question: does the adapted source retain the branching and small-scale variety required for the pilot?',font=small,fill='black')
    for col,title in enumerate(('Actual reference','Junction-centred geometry','Same geometry; source tilt removed')):
        draw.text((20+620*col,113),title,font=small,fill='black')
    for i,(ident,original,adapted,relative,rec) in enumerate(plots):
        top=150+i*670;lat,lon=rec['centre_latlon']
        draw.text((20,top),f'{ident} | source frame centre {lat:.4f}, {lon:.4f} | branch shift {rec["junction_shift_m"]:.1f} m',font=font,fill='black')
        for col,a in enumerate((original,adapted,relative)):
            rgb=RD.render(a,.075,exag=2.,shade_transfer=(0.,1.))
            page.paste(Image.fromarray(rgb).resize((576,576),Image.Resampling.NEAREST),(20+620*col,top+34))
            rms=next(iter(rec['metrics'][('original','geometry_only','plane_replaced')[col]]['supported_band_rms_m'].values()))
            draw.text((20+620*col,top+615),f'0.3-1.2 km supported band RMS: {rms:.3f} m',font=small,fill='black')
        draw.line((20,top+651,127,top+651),fill='black',width=4)
        draw.text((139,top+640),'1 km | Geometry-only and plane-replaced results remain reference tests; no target heights set.',font=small,fill='black')
    plate=out/'adaptation_review.png';page.save(plate)
    record=dict(status='ACTUAL_SOURCE_METHOD_REVIEW_NOT_TERRAIN_ADMISSION',references=records,
        config_sha256=digest(cfg_path),payload_sha256=digest(payload),plate_sha256=digest(plate),
        inspector_sha256=digest(__file__),adapter_sha256=digest(F.__file__),metrics_sha256=digest(M.__file__),
        renderer_sha256=digest(RD.__file__),seconds=time.perf_counter()-started,terrain_attempts=0,
        qualified_bank=False,author_review='pending',retained_frame='source reference coordinates only')
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(dict(references=len(records),seconds=record['seconds'],plate=str(plate))),flush=True)

if '--adaptation' in sys.argv:
    inspect_adaptation()
    raise SystemExit(0)

'''
needle="if '--eligibility' in sys.argv:\n"
body=raw.decode('utf-8');assert body.count(needle)==1;body=body.replace(needle,addition+needle)
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
dest=here/'_scratch/earth_source_inspection_20261031_v8.py';data=body.encode('utf-8')
if dest.exists():assert dest.read_bytes()==data
else:dest.write_bytes(data)
print(dest.name,hashlib.sha256(data).hexdigest())
