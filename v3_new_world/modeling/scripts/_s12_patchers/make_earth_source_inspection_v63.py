"""Inspector62 extension for the connected soft-profile field review.
REUSE CHECK: existing PIL scientific profile axes/coverage contract, immutable
F124 saved guide and its independent38181-node identity/objective readback.
Only one new layout; no terrain rendering, water acceptance or invented data.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]/'_scratch';old=(p/'earth_source_inspection_20261031_v62.py').read_text(encoding='utf-8')
helper='''
def inspect_connected_soft_profile():
    ap=argparse.ArgumentParser()
    for key in ('connected-soft-profile','identity','references','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.connected_soft_profile);out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def digest(p):
        with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    report=read(src/'READBACK.json');check=read(a.identity);meta=read(Path(a.references)/'READBACK.json');assert check['status']=='CONNECTED_PROFILE_IDENTITY_PASS' and digest(src/'profile_guidance.npz')==check['payload_sha256']==report['payload_sha256']
    with np.load(src/'profile_guidance.npz') as f:p={k:f[k] for k in f.files}
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',31);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2400,2620),'white');d=ImageDraw.Draw(page)
    d.text((30,20),'Connected regional profiles | preserve varied slopes without forcing flat beds',font=title,fill='black')
    d.text((30,65),'Same six accepted sources and complete connected course graph. Only the physical anchor is fixed; source endpoints remain free.',font=font,fill='black')
    d.line((30,120,80,120),fill='#252525',width=3);d.text((95,105),'Original observations at their placed datum',font=font,fill='black');d.line((740,120,790,120),fill='#0066c2',width=3);d.text((805,105),'Proposed soft guidance',font=font,fill='black')
    d.text((30,155),'This is a longitudinal guidance field, not a carved surface, mandatory river path, water surface or drainage pass.',font=font,fill='#9c2020')
    def chart(box,x,z,y):
        left,top,right,bottom=box;x=np.asarray(x);low=min(z.min(),y.min());high=max(z.max(),y.max());pad=max(.05,(high-low)*.06);low-=pad;high+=pad
        xp=lambda v:left+(v-x[0])/(x[-1]-x[0])*(right-left)
        yp=lambda v:bottom-(v-low)/(high-low)*(bottom-top)
        for v in np.linspace(low,high,5):
            py=yp(v);d.line((left,py,right,py),fill='#e0e0e0');d.text((left-68,py-10),f'{v:.1f}',font=small,fill='black')
        for v in np.linspace(x[0],x[-1],5):
            px=xp(v);d.line((px,top,px,bottom),fill='#eeeeee');d.text((px-22,bottom+8),f'{v/1000:.2f}',font=small,fill='black')
        d.line([(xp(v),yp(h)) for v,h in zip(x,z)],fill='#252525',width=2);d.line([(xp(v),yp(h)) for v,h in zip(x,y)],fill='#0066c2',width=3);d.rectangle(box,outline='black')
        d.text((left,top-28),'Placed guide height (m)',font=small,fill='black');d.text((right-230,bottom+35),'Downstream distance (km)',font=small,fill='black')
    coverage=[]
    for i,row in enumerate(report['references']):
        key=row['id'];left=30+(i%2)*1190;top=220+(i//2)*510;centre=next(r for r in meta['references'] if r['id']==key)['geometry']['centre_latlon']
        d.text((left,top),key.replace('_',' ').title()+f' | bank {centre[0]:.4f}, {centre[1]:.4f}',font=font,fill='black')
        chart((left+80,top+75,left+1110,top+355),p[key+'_distance_m'],p[key+'_raw_m'],p[key+'_soft_m'])
        d.text((left,top+425),f'Regional fall {row["regional_drop_before_m"]:.2f} -> {row["regional_drop_after_m"]:.2f} m; longest near-flat {row["longest_near_flat_m"]:.0f} m',font=font,fill='black')
        d.text((left,top+463),f'Median / largest local change: {row["median_change_m"]:.3f} / {row["maximum_change_m"]:.2f} m; {row["nodes"]} nodes shown',font=small,fill='black')
        coverage.append(dict(id=key,expected_nodes=row['nodes'],rendered_nodes=len(p[key+'_raw_m'])))
    top=1790;d.text((30,top),'Receiving course | physical anchor 39.841711, 83.894465 at 308.086334 m',font=title,fill='black')
    chart((110,top+85,2300,top+410),p['receiving_distance_m'],p['receiving_raw_m'],p['receiving_soft_m'])
    d.text((30,2255),'Prior strictly ordered guide: 260 m shelf. New connected soft guide: longest near-flat segment 25 m; anchor exact.',font=font,fill='black')
    d.text((30,2300),'Small uphill bed variations remain. Actual water storage/overflow, complete banks and onward receiving terrain still need qualification.',font=font,fill='#9c2020')
    d.text((30,2340),'Source bank coverage narrows to 25 m on one side near the end. Known source support is not a final bank boundary or approved exit.',font=small,fill='black')
    d.text((30,2380),'The old candidate\u2019s 28 m depression remains rejected; it would place spill water about 10 m above the preserved outlet.',font=small,fill='black')
    d.text((30,2430),'Question: does this soft guidance retain the regional slope changes and variety you want for continued qualification?',font=font,fill='black')
    d.text((30,2480),'Review of profile detail only. No terrain retry, erosion, lake acceptance or final-terrain approval. Near-flat diagnostic: |grade| <= 0.01 m/km.',font=small,fill='black')
    d.text((30,2520),'All 38,181 original source-node inputs exact; 38,471 registered guide nodes solved. Preserved valley/ridge surface arrays are unchanged.',font=small,fill='black')
    image=out/'comparison.png';page.save(image)
    result=dict(status='CONNECTED_SOFT_PROFILE_NEW_FIELD_REVIEW',layouts=1,images=[dict(path=str(image),sha256=digest(image))],coverage=coverage,receiving_nodes=len(p['receiving_raw_m']),source_payload_sha256=report['payload_sha256'],identity_report_sha256=digest(a.identity),not_terrain=True,not_hydraulic_admission=True)
    (out/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')

if '--connected-soft-profile' in sys.argv:
    inspect_connected_soft_profile()
    raise SystemExit(0)

'''
pos=old.index('def inspect_profile_qualification():');text=old[:pos]+helper+old[pos:];ast.parse(text);dest=p/'earth_source_inspection_20261031_v63.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
