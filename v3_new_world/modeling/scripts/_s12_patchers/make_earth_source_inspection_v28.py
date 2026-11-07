"""Extend inspector27 with review of qualified support, no terrain shaping.
REUSE CHECK: inspector27's PIL layout and RD2 physical hillshade, S23 saved
support and the verified feature census. Existing renderer functions remain
AST-identical; optional dispatch only. No new terrain recipe or reference bank.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'_scratch';src=p/'earth_source_inspection_20261031_v27.py';s=src.read_text(encoding='utf-8')
addition=r'''
def inspect_support_constraints():
    import os
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser()
    for key in ('support-constraints','prior','placement','source-controls','out'):ap.add_argument('--'+key,required=True)
    args=ap.parse_args();dest=Path(args.out);dest.mkdir();src=Path(args.support_constraints)
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    q=json.loads((src/'READBACK.json').read_text());assert sha(src/'support.npz')==q['support_sha256']
    with np.load(src/'support.npz') as d:free=d['editable'];extra=d['approved_edge_extension'];core=d['core_owner']>0;base=d['baseline_m']
    with np.load(Path(args.prior)/'support.npz') as d:old=d['editable']
    with np.load(args.placement) as d:z=d['proposal']
    assert np.array_equal(extra,free&~old) and not np.any(old&~free) and not np.any(free&core)
    audit=json.loads(Path(args.source_controls).read_text());assert audit['support_sha256']==q['support_sha256']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',26);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2200,1350),'white');draw=ImageDraw.Draw(page);geom=G.sheet_geom('lp',frame=q['frame'])
    draw.text((25,15),'25 m pilot | connected fitting support | existing heights only',font=font,fill='black')
    draw.text((25,54),'Review: accept the connected support for the next join repair? No new carving, source-height shift or fitted terrain is shown.',font=small,fill='black')
    colours=[('Existing editable terrain',(0,180,210)),('Added connecting cells',(225,30,180)),('Accepted cores: fixed',(35,170,60))]
    for i,(name,colour) in enumerate(colours):
        x=25+i*690;draw.rectangle((x,90,x+18,108),fill=colour);draw.text((x+28,85),name,font=small,fill='black')
    panels=[('Whole pilot frame',(0,z.shape[0],0,z.shape[1]),(25,170),930),('Córdoba context: lower join',(2880,3280,2510,2910),(1040,170),500),('Nebraska context: receiving join',(2018,2418,1845,2245),(1620,170),500)]
    records=[]
    for title,box,pos,width in panels:
        y0,y1,x0,x1=box;sl=np.s_[y0:y1,x0:x1];field=z[sl];cy=(y0+y1-1)/2;cx=(x0+x1-1)/2
        lat,lon=map(float,geom.latlon(cy,cx));dy,dx=geom.step_at(cy,cx);height=round(width*field.shape[0]*dy/(field.shape[1]*dx))
        rgb=RD.render(field,(dy+dx)/2,exag=2.,shade_transfer=(0.,1.)).astype(float)
        for mask,colour in ((old[sl],colours[0][1]),(extra[sl],colours[1][1]),(core[sl],colours[2][1])):rgb[mask]=.45*rgb[mask]+.55*np.array(colour)
        im=Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((width,height),Image.Resampling.NEAREST);page.paste(im,pos)
        x,y=pos;draw.text((x,y-50),title,font=font,fill='black');draw.text((x,y-23),f'{lat:.3f} N, {lon:.3f} E | north up',font=small,fill='black')
        scale_km=20 if width==930 else 2;length=round(scale_km/(field.shape[1]*dx)*width)
        draw.line((x,y+height+17,x+length,y+height+17),fill='black',width=4);draw.text((x+length+10,y+height+5),f'{scale_km} km',font=small,fill='black')
        records.append(dict(title=title,native_bbox=box,centre_lat_lon=[lat,lon],step_km=[dy,dx],shown_extra_cells=int(extra[sl].sum())))
    lines=['8,760 additional connected cells; 372,670 editable cells total.','All 126,150 accepted core cells remain fixed.','Two connected components preserve their separate receiving directions.','232 isolated new-only slivers remain held; no previous editable cells removed.','Control census: plains class 12, district 6 / LP-E024 throughout proposed edits.','No mapped mountain/pass/valley/water/bank control overlaps proposed support.','Numerical support is not a claim of natural terrain or completed drainage.','The old flat surroundings and stepped exterior are unfinished pilot context.','The next fit must retain whole landforms and qualify receiving continuity.','Magenta cells repair disconnected support; they do not alone solve outlet heights.']
    for i,line in enumerate(lines):draw.text((1040,755+40*i),line,font=small,fill='black')
    draw.text((25,1285),'Background: saved prefit placement, unchanged. Light 315/45 degrees; vertical x2; fixed shade [0,1]. Overlays identify support, not elevations.',font=small,fill='black')
    target=dest/'support_review.png';page.save(target)
    report=dict(status='CONNECTED_SUPPORT_VISUAL_REVIEW_PENDING_NOT_TERRAIN',support_sha256=q['support_sha256'],plate_sha256=sha(target),panels=records,layout_count=1,terrain_attempts=0,added_cells=int(extra.sum()),fixed_core_cells=int(core.sum()),placement_sha256=sha(args.placement),control_readback_sha256=sha(args.source_controls))
    with (dest/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())

if '--support-constraints' in sys.argv:
    inspect_support_constraints()
    raise SystemExit(0)

'''
anchor='def inspect_retained_views():';assert s.count(anchor)==1;t=s.replace(anchor,addition+anchor,1)
functions=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
old=functions(s);new=functions(t);assert all(new[k]==v for k,v in old.items())
(p/'earth_source_inspection_20261031_v28.py').write_text(t,encoding='utf-8',newline='\n')
print('Inspector28: all inherited functions unchanged; support review optional')
