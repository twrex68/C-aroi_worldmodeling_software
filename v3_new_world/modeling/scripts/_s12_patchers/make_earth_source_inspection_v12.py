"""Read-only repetition audit in the existing source inspector.
REUSE CHECK: v11 renderer/inspection line; v35 placement metadata; v36 durable
height batches. No new sampling, terrain generation or acceptance threshold.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1]
old=here/'_scratch/earth_source_inspection_20261031_v11.py';raw=old.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ff4504eb44ae5940788abb517e06758dc71d2e8a70b7c47d46f32eb511d6edf2'
addition=r'''
def inspect_placement_repetition():
    import os,itertools
    ap=argparse.ArgumentParser()
    for key in ('placement-review','sampled','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();folder=Path(a.placement_review);sampled=Path(a.sampled);out=Path(a.out);out.mkdir()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    plan=json.loads((folder/'PLACEMENT.json').read_text());receipt=json.loads((sampled/'READBACK.json').read_text())
    assert sha(folder/'PLACEMENT.json')==receipt['source_manifest_sha256']
    arrays=[];reports=[];count=0
    for chunk in receipt['chunks']:
        p=Path(chunk['record_path']);assert sha(p)==chunk['record_sha256'];r=json.loads(p.read_text())
        assert r['start']==count;count=r['stop'];payload=Path(r['payload_path']);assert sha(payload)==r['payload_sha256']
        with np.load(payload) as d:arrays.extend(d['means'])
        reports.extend(r['placements'])
    arrays=np.asarray(arrays);assert len(arrays)==len(plan['placements'])==count
    groups={};pairs=[]
    for i,p in enumerate(plan['placements']):
        if p['full_owned_block']:groups.setdefault(p['primary_template'],[]).append(i)
    for template,indices in groups.items():
        for i,j in itertools.combinations(indices,2):
            x=arrays[i]-arrays[i].mean();best=None
            for turns in range(4):
                y=np.rot90(arrays[j],turns);y=y-y.mean()
                corr=float(np.sum(x*y)/np.sqrt(np.sum(x*x)*np.sum(y*y)))
                if best is None or corr>best['correlation']:
                    best=dict(first=i+1,second=j+1,rotation_for_comparison=turns,correlation=corr,
                        difference_rms_m=float(np.sqrt(np.mean((x-y)**2))),source_relief_rms_m=float(np.sqrt(np.mean(x*x))),
                        reference_id=plan['placements'][i]['reference_id'],template=template)
            pairs.append(best)
    refs=list(plan['source_template_counts']);selected=[max((p for p in pairs if p['reference_id']==ident),key=lambda p:p['correlation']) for ident in refs]
    page=Image.new('RGB',(1540,2600),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    draw.text((20,12),'Placement admission audit | highest rotation-aligned repeated-neighbourhood pair per source',font=font,fill='black')
    draw.text((20,44),'Saved source inputs only; NOT joined Cëaroi terrain. Datum shifted to 300 m; relief unchanged.',font=small,fill='black')
    draw.text((20,72),'Same physical scale/light 315/45, vertical x2, shade [0,1]. Right patch rotated for comparison.',font=small,fill='black')
    for row,pair in enumerate(selected):
        top=110+row*410;i=pair['first']-1;j=pair['second']-1
        draw.text((20,top),pair['reference_id'].replace('_',' '),font=font,fill='black')
        for col,(idx,turns) in enumerate(((i,0),(j,pair['rotation_for_comparison']))):
            z=np.rot90(arrays[idx],turns);rgb=RD.render(z-z.mean()+300.,.075,exag=2.,shade_transfer=(0.,1.))
            page.paste(Image.fromarray(rgb).resize((340,340),Image.Resampling.NEAREST),(20+col*390,top+30))
            draw.text((20+col*390,top+374),f'Placement {idx+1}, rotation {turns*90} deg',font=small,fill='black')
        one=plan['placements'][i];two=plan['placements'][j]
        draw.text((815,top+40),f'Height correlation: {pair["correlation"]:.6f}',font=font,fill='black')
        draw.text((815,top+75),f'Datum-removed difference RMS: {pair["difference_rms_m"]:.3f} m',font=small,fill='black')
        draw.text((815,top+105),f'Patch relief RMS: {pair["source_relief_rms_m"]:.3f} m',font=small,fill='black')
        draw.text((815,top+140),'Same primary feature; distinct nonaffine controls.',font=small,fill='black')
        draw.text((815,top+175),f'First target rows/columns: {one["bbox_yxyx"]}',font=small,fill='black')
        draw.text((815,top+205),f'Second target rows/columns: {two["bbox_yxyx"]}',font=small,fill='black')
        draw.text((815,top+240),'Both target blocks wholly editable.',font=small,fill='black')
        draw.text((815,top+270),'Display uses 75 m nominal; target E-W is 73.6–75 m.',font=small,fill='black')
        draw.line((815,top+330,928,top+330),fill='black',width=4)
        draw.text((940,top+317),'1 km nominal; source patches about 3 km across',font=small,fill='black')
    plate=out/'placement_repetition.png';page.save(plate)
    record=dict(status='PLACEMENT_REPETITION_AUDIT_NOT_ADMISSION',source_manifest_sha256=sha(folder/'PLACEMENT.json'),
        sampled_receipt_sha256=sha(sampled/'READBACK.json'),pairs=pairs,selected=selected,
        pair_count=len(pairs),correlation_percentiles=dict(zip(('p50','p90','p95','p99','max'),map(float,np.percentile([p['correlation'] for p in pairs],[50,90,95,99,100])))),
        plate_sha256=sha(plate),inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),layout_count=1,
        limitations=['Audit targets within-template repetition; cross-template overlaps still require assessment.',
            'Correlation is descriptive, not an invented acceptance cutoff.','No target height, hydrology or morphology pass.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps({k:v for k,v in record.items() if k not in ('pairs','selected')}),flush=True)

if '--placement-review' in sys.argv:
    inspect_placement_repetition()
    raise SystemExit(0)

'''
body=raw.decode();anchor="if '--sampling-review' in sys.argv:"
assert body.count(anchor)==1;body=body.replace(anchor,addition+anchor)
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
data=('# REUSE CHECK v12: retained-source repetition audit; see patcher.\n'+body).encode();p=here/'_scratch/earth_source_inspection_20261031_v12.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
