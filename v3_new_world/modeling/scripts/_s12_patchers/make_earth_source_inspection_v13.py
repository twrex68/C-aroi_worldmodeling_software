"""Connected branch field comparison in the existing inspector line.
REUSE CHECK: v12 retained-array inspector, v2 fixed-transfer renderer and the
approved eligibility imagery/locator. No producer, solver or new source bank.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];old=here/'_scratch/earth_source_inspection_20261031_v12.py';raw=old.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='c20a92ca6f64c0c5e59ea4b431832bc600bc81d409158e7ca5d67e4273c9a5ed'
addition=r'''
def inspect_branch_review():
    import os
    from scipy import ndimage
    ap=argparse.ArgumentParser()
    for key in ('branch-review','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();ev=Path(a.branch_review);out=Path(a.out);out.mkdir()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    src=ev/'branch_composition_20261101_v3';check=ev/'branch_fit_readback_20261101'
    receipt=json.loads((check/'READBACK.json').read_text());comp=json.loads((src/'COMPOSITION.json').read_text())
    assert sha(receipt['fit_path'])==receipt['fit_sha256'] and sha(check/'comparisons.npz')==receipt['comparison_sha256']
    eligibility=json.loads((ev/'source_eligibility_20261031/INSPECTION.json').read_text());assert sha(ev/'source_eligibility_20261031/source_masks.npz')==eligibility['payload_sha256']
    refs={r['id']:r for r in json.loads((ev/'source_adaptation_20261031/READBACK.json').read_text())['references']}
    with np.load(receipt['fit_path']) as d:z=d['fitted'];valid=d['valid']
    with np.load(src/'branch_input.npz') as d:field={k:d[k] for k in d.files}
    page=Image.new('RGB',(1840,3960),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'Connected branch recomposition | six accepted GIS sources | source-method test, NOT Cëaroi terrain',font=font,fill='black')
    draw.text((20,48),'All terrain panels: 75 m/cell, 6 display pixels/cell; light 315/45, vertical x2, fixed shade [0,1].',font=small,fill='black')
    draw.text((20,76),'Datum shifted only for colour comparison; no relief amplification or image contrast normalization.',font=small,fill='black')
    nearest=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True);full=z[tuple(nearest)]
    rgb=RD.render(full+300.-float(z[valid].mean()),.075,exag=2.,shade_transfer=(0.,1.));rgb[~valid]=(240,240,240)
    page.paste(Image.fromarray(rgb).resize((z.shape[1]*6,z.shape[0]*6),Image.Resampling.NEAREST),(20,116))
    origin=field['origin_yx'];palette=['#c2185b','#0066cc','#aa6600','#00a090','#8822bb','#bb3333']
    for u,col in zip(comp['units'],palette):
        yy,xx=np.array(u['receiving_yx_global'])-origin;px=20+(xx+.5)*6;py=116+(yy+.5)*6
        draw.ellipse((px-7,py-7,px+7,py+7),outline=col,width=2);draw.text((px+8,py-14),str(u['unit_id']),font=small,fill=col)
    draw.text((985,125),'Whole connected field: 11.55 x 6.90 km',font=font,fill='black')
    draw.text((985,165),'Numbers identify new receiving connections.',font=small,fill='black')
    for i,u in enumerate(comp['units']):draw.text((985,205+32*i),str(u['unit_id'])+'. '+u['reference_id'].replace('_',' '),font=small,fill=palette[i])
    for j,line in enumerate(('12,869 valid cells; every cell reaches the test outlet.','2,159 prescribed source edges descend.','1,871 retain their original steepest receiver.','Open context: no Cëaroi fixed-boundary proof here.','Magenta outlines below = complete selected source unit.','Source/output crops use source orientation for comparison.','Outside each outline is context, including other donors.')):
        draw.text((985,425+j*28),line,font=small,fill='black')
    draw.line((985,645,1065,645),fill='black',width=4);draw.text((1080,632),'1 km at every terrain panel',font=small,fill='black')
    with np.load(check/'comparisons.npz') as arrays,np.load(ev/'source_eligibility_20261031/source_masks.npz') as ctx:
        for i,(u,metrics) in enumerate(zip(comp['units'],receipt['comparisons'])):
            ident=u['reference_id'];ref=refs[ident];top=720+i*530;source=arrays[ident+'_source'];adapted=arrays[ident+'_output'];selected=arrays[ident+'_selected'];usable=np.isfinite(adapted)
            lat,lon=ref['centre_latlon'];draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | Earth context {lat:.4f}, {lon:.4f} | each inset 5.25 x 5.25 km',font=font,fill='black')
            for col,title in enumerate(('Earth source at 75 m','Recomposed field at source location','Scientific imagery of source')):draw.text((20+460*col,top+32),title,font=small,fill='black')
            edge=selected&~ndimage.binary_erosion(selected)
            for col,terrain in enumerate((source,adapted)):
                ok=np.isfinite(terrain);nearest=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True);display=terrain[tuple(nearest)]
                # Each panel is datum-centred; gradients and relief are unchanged.
                rgb=RD.render(display+300.-float(terrain[selected&ok].mean()),.075,exag=2.,shade_transfer=(0.,1.));rgb[~ok]=(240,240,240);rgb[edge]=(239,0,170)
                page.paste(Image.fromarray(rgb).resize((420,420),Image.Resampling.NEAREST),(20+460*col,top+60))
            e0,n0,e1,n1=np.array(ref['eligible_box_km']);box=((e0+.375+9)/.075,(9-(n1-.375))/.075,(e1-.375+9)/.075,(9-(n0+.375))/.075)
            image=Image.fromarray(ctx[ident+'_imagery_rgb']).crop(box).resize((420,420),Image.Resampling.LANCZOS)
            mark=ImageDraw.Draw(image)
            for sy,sx in np.argwhere(edge):mark.rectangle((sx*6,sy*6,sx*6+5,sy*6+5),fill='#ef00aa')
            page.paste(image,(940,top+60))
            bands=metrics['band_rms_m'];change=100*(bands['output']['0.3-1.2km']/bands['source']['0.3-1.2km']-1) if bands else float('nan')
            notes=[f'Complete unit: {metrics["source_cells"]} cells',f'Supported detail change: {change:+.1f}%',f'Band support: {metrics["supported_band_cells"]} cells',f'Height correlation: {metrics["source_height_correlation"]:.3f}','Correlation is NOT a pass/fail rule.','Cultivation/minor works remain','visible in the source imagery.','No source lithology assigned','to Cëaroi by this comparison.']
            for j,line in enumerate(notes):draw.text((1400,top+75+j*31),line,font=small,fill='black')
            draw.text((20,top+490),'0.3–1.2 km band uses full filter support; outlines show complete source branches, not political/geological boundaries.',font=small,fill='black')
    plate=out/'branch_review.png';page.save(plate)
    record=dict(status='CONNECTED_BRANCH_COMPARISON_PENDING_INSPECTION',plate_sha256=sha(plate),input_readback_sha256=sha(check/'READBACK.json'),inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),layout_count=1,terrain_attempts=0)
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(record),flush=True)

if '--branch-review' in sys.argv:
    inspect_branch_review()
    raise SystemExit(0)

'''
body=raw.decode();anchor="if '--placement-review' in sys.argv:";assert body.count(anchor)==1;body=body.replace(anchor,addition+anchor)
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)};after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
data=('# REUSE CHECK v13: connected branch source/field/imagery review; see patcher.\n'+body).encode();p=here/'_scratch/earth_source_inspection_20261031_v13.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
