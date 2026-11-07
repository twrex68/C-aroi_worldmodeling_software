"""Extend existing scientific inspector with held-out reconstruction diagnosis."""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v52.py').read_text(encoding='utf-8')
addition='''
def inspect_gap_reconstruction():
    from scipy import ndimage
    ap=argparse.ArgumentParser()
    for key in ('gap-validation','cases','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    cases=read(Path(a.cases)/'READBACK.json');validation=read(Path(a.gap_validation)/'READBACK.json');page=Image.new('RGB',(1770,3380),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20);title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',30)
    d.text((20,15),'Hidden-ground reconstruction | diagnostic, NOT qualified terrain',font=title,fill='black')
    d.text((20,60),'Measured ground / fitted gap: identical scale, light and height palette. Magenta = hidden test area; blue = unknown water.',font=small,fill='black')
    d.text((20,94),'All error and relief figures below concern hidden known ground only. Unchanged surroundings do not count as success.',font=small,fill='black')
    rows=[]
    for i,c in enumerate(cases['references']):
        r=next(r for r in validation['references'] if r['id']==c['id']);assert digest(c['truth'])==c['truth_sha256'] and digest(r['payload'])==r['payload_sha256']
        with np.load(c['truth']) as f:z=f['height_m'];gap=f['hidden'];course=f['course_yx'];dist=f['distance_m'];valid=f['truth_valid'] if 'truth_valid' in f.files else np.ones(z.shape,bool)
        with np.load(r['payload']) as f:terrain=f['height_m']
        y=145+i*530;h,w=z.shape;dw=500;dh=round(dw*h/w);boundary=gap&~ndimage.binary_erosion(gap);d.text((20,y),c['id'].replace('_',' ').title()+' | measured Earth',font=font,fill='black');d.text((550,y),'Reconstruction',font=font,fill='black')
        for x,field in ((20,z),(550,terrain)):
            rgb=RD.render(field-float(z.mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));page.paste(Image.fromarray(rgb).resize((dw,dh),Image.Resampling.NEAREST),(x,y+35))
            for yy,xx in zip(*np.nonzero(~valid)):
                px=x+(xx+.5)*dw/w;py=y+35+(yy+.5)*dh/h;d.rectangle((px-1,py-1,px+1,py+1),fill='#0099ff')
            for yy,xx in zip(*np.nonzero(boundary)):
                px=x+(xx+.5)*dw/w;py=y+35+(yy+.5)*dh/h;d.rectangle((px-1,py-1,px+1,py+1),fill='#ed00bf')
            d.line((x,y+dh+49,x+dw*1000/(w*25),y+dh+49),fill='black',width=3);d.text((x+170,y+dh+36),'1 km',font=small,fill='black')
        x=1090;d.text((x,y),'Independent hidden-ground comparison',font=font,fill='black')
        lines=[f"Height error RMS {r['height_rmse_m']:.2f} m; maximum {r['height_max_abs_error_m']:.2f} m",f"Gap raw pits: Earth {r['source_raw_gap_pits']} / fitted {r['candidate_raw_gap_pits']}",f"Measured course uphill links after fit: {r['candidate_course_uphill_links']}",f"Guidance: {r['guidance']['reference_id']}",f"Relief p95-p05: {r['source_hidden_relief_p95_p05_m']:.2f} / {r['candidate_hidden_relief_p95_p05_m']:.2f} m",'Course below is independent truth, not a fit input.']
        for k,t in enumerate(lines):d.text((x,y+42+k*29),t,font=small,fill='black')
        yy,xx=course.T;good=valid[yy,xx];s0=z[yy,xx];s1=terrain[yy,xx];lo=min(s0[good].min(),s1[good].min());hi=max(s0[good].max(),s1[good].max());left=x+10;top=y+240;ww=600;hh=160
        d.rectangle((left,top,left+ww,top+hh),outline='#777777');d.text((left,top-24),f'Height {lo:.1f}–{hi:.1f} m; course {dist[-1]/1000:.2f} km',font=small,fill='black')
        for series,color in ((s0,'#333333'),(s1,'#d43b22')):
            points=[(left+float(t)/max(float(dist[-1]),1)*ww,top+hh-(float(v)-lo)/max(hi-lo,1e-9)*hh) for t,v in zip(dist,series)]
            for k in range(len(points)-1):
                if good[k] and good[k+1]:d.line(points[k:k+2],fill=color,width=3)
        d.text((x,y+425),'Black: measured Earth. Red: reconstruction.',font=small,fill='black');d.text((x,y+456),'Finite windows: no complete-catchment claim.',font=small,fill='black');rows.append(dict(id=c['id'],truth_sha256=c['truth_sha256'],candidate_sha256=r['payload_sha256']))
    d.text((20,3335),'25 m samples; 315/45 light; vertical exaggeration x2. No physical erosion or Cëaroi terrain changed.',font=small,fill='black');dest=out/'comparison.png';page.save(dest)
    (out/'READBACK.json').write_text(json.dumps(dict(status='RECONSTRUCTION_DIAGNOSTIC_NOT_ACCEPTANCE',plate=str(dest),plate_sha256=digest(dest),references=rows,layouts=1,physical_steps=0,terrain_attempts=0,renderer_sha256=digest(RD.__file__)),indent=2),encoding='utf-8')

if '--gap-validation' in sys.argv:
    inspect_gap_reconstruction();raise SystemExit

'''
new=old.replace('def inspect_gap_cases():',addition+'def inspect_gap_cases():',1);ast.parse(new);dest=p/'_scratch/earth_source_inspection_20261031_v53.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
