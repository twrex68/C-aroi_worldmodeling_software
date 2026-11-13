"""Fixed roster page, reusing house terrain rendering; never edits source heights."""
from pathlib import Path
from collections import Counter
import argparse,json,hashlib,sys,traceback,zipfile,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import minimum_filter
from cearoi_render_v2 import render

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
COL={'preferred':'#197b62','reserve':'#b77a16','gap':'#a23965','reject':'#8e4848'}
SHORT={'Europe':'EU','Asia':'AS','Africa':'AF','North America':'NA','South America':'SA','Oceania':'OC'}
NAMES={'D02-front':'Collision fronts','D02-hinterland':'Collision hinterlands','D05':'Rounded dissected uplands','D06':'Extensional basin and range','D07':'Rifts and grabens','D08':'Plateaus and escarpments','D11':'Piedmont fans','D13':'Lake-rich lowlands','D16':'Rocky coasts and islands','D17-mouth':'River-mouth plains','D17-lake':'Lake-margin plains'}
SPEC={
 'D02-front':'Structural ridge spacing; ridge-strike continuity. Front/core comes from geology, not relief alone.',
 'D02-hinterland':'Structural ridge spacing; ridge-strike continuity. Separate internal ridges, glaciers and frontal belts.',
 'D05':'Ridge-top signed Laplacian (250 m radius); mapped tributary spacing along complete 4 km transects.',
 'D06':'Repeated range spacing; basin-fill area fraction. One intermontane basin does not prove extension.',
 'D07':'Mapped structural graben width; shoulder-to-floor relief. Submerged floor is unavailable ground.',
 'D08':'Mapped escarpment area fraction; step height. Tableland interior, rim and deep canyon stay separate.',
 'D11':'Fan-surface interior concavity; toe slope. Bedrock catchments and receiving plains are context.',
 'D13':'Natural-lake area fraction; censored lake-size distribution. HydroLAKES >=10 ha is discovery only.',
 'D16':'Matched-scale shoreline indentation; persistent rock-island density per coastal length. Tide datum matters.',
 'D17-mouth':'Mapped distributary density; dry-plain gradient to receiving water. Marsh and works are not ground cores.',
 'D17-lake':'Dry-plain gradient to lake; mapped shore-platform/terrace width. Water level and regulation remain open.'}

def provider_family(c):
    s=c['provider'].upper()
    for tokens,family in [(['US3DEP','USGS'],'USGS'),(['LINZ'],'LINZ'),(['SWISS'],'swisstopo'),(['PNOA'],'IGN Spain'),(['IGNFR'],'IGN France'),(['ARCTICDEM'],'PGC ArcticDEM'),(['COPERNICUS'],'Copernicus')]:
        if any(t in s for t in tokens):return family
    return c['provider'].split(' (')[0]

def main():
    ap=argparse.ArgumentParser()
    for k in ('root','work','out','manifest'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.work.mkdir();a.out.mkdir()
    sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
    m=read(a.manifest);base=a.root/'ChatGPT/world_model/evidence/ncr13';ctl=read(base/'CONTROL.json')
    screenpath=a.root/m['screen'];assert sha(screenpath)==m['screen_sha256']
    screen=read(screenpath);assert screen['completed'] and screen['download_bytes']==0
    grids={r['retained_id']:r for r in screen['items']}
    geom={(r['bank_id'],r['candidate_id']):r for r in screen['proposed_geometries']}
    cats=read(base/'catalogue_r1/out/SCREEN_PLAN.json')['catalogues']
    locator=a.root/m['locator'];assert sha(locator)==m['locator_sha256']
    with zipfile.ZipFile(locator) as z:
        names=[n for n in z.namelist() if n.endswith('.raw')];assert len(names)==1
        land=json.loads(z.read(names[0]))
    fonts={n:ImageFont.truetype(m['font'],n) for n in (20,22,23,24,26,28,32,42,48)}
    pages=[];checks=[];records=[]
    for catref in cats:
        cp=a.root/catref['path'];assert sha(cp)==catref['sha256'];cat=read(cp);b=cat['bank_id'];rows=cat['candidates']
        sig=base/'signatures'/b/'SIGNATURE.md';assert sha(sig)==ctl['accepted_signatures'][b]['signature_sha256']==cat['signature_sha256']
        permit=next(x for x in ctl['layout_permits'] if x['bank_id']==b)
        assert permit['state']==('claimed' if m['render'] else 'unclaimed')
        im=Image.new('RGB',(3600,2600),'#f4f1e9');d=ImageDraw.Draw(im);textchecks=[]
        def line(text,xy,size=26,color='#20313a',maxwidth=None):
            bb=d.textbbox(xy,str(text),font=fonts[size]);assert bb[0]>=0 and bb[2]<3600 and bb[3]<2600,(b,text,bb)
            if maxwidth is not None:assert bb[2]-bb[0]<=maxwidth,(b,text,bb,maxwidth)
            d.text(xy,str(text),font=fonts[size],fill=color);textchecks.append([str(text),list(bb)])
        def wrap(text,xy,width,size=26,gap=33,maxbottom=2600):
            words=str(text).split();current='';y=xy[1]
            for w in words:
                trial=(current+' '+w).strip()
                if current and d.textlength(trial,font=fonts[size])>width:
                    line(current,(xy[0],y),size,maxwidth=width);y+=gap;current=w
                else:current=trial
            if current:line(current,(xy[0],y),size,maxwidth=width);y+=gap
            assert y<=maxbottom,(b,text,y,maxbottom)
            return y
        line(b+'  |  '+NAMES[b],(40,25),48)
        line('ROSTER PROPOSAL, NOT QUALIFIED SOURCES  |  13 Nov 2026  |  50 m generative terrain reference banks',(42,86),26)
        d.rounded_rectangle((35,140,1245,705),radius=14,fill='white',outline='#c4c8c4',width=2)
        line('World locator: every longlist entry',(55,153),28)
        X,Y,W,H=60,205,1160,435
        def mp(lon,lat):return X+(lon+180)/360*W,Y+(90-lat)/150*H
        for lon in range(-180,181,60):d.line([mp(lon,-60),mp(lon,90)],fill='#e0e7e5',width=1)
        for lat in (-60,-30,0,30,60,90):d.line([mp(-180,lat),mp(180,lat)],fill='#e0e7e5',width=1)
        for feature in land['features']:
            g=feature['geometry'];polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
            for poly in polys:
                if max(p[1] for p in poly[0]) < -60:continue
                pts=[mp(float(lon),float(lat)) for lon,lat,*_ in poly[0]]
                d.polygon(pts,fill='#d7dfd4',outline='#a9b8ad')
        occupied=[];symbols=[]
        for c in rows:
            lat,lon=c['centre_latlon'];x,y=mp(lon,lat);s=str(c['number']);w=d.textlength(s,font=fonts[20])+8
            found=None
            for radius in (12,30,50,75,105,145):
                for angle in (0,45,90,135,180,225,270,315):
                    xx=x+radius*math.cos(math.radians(angle));yy=y+radius*math.sin(math.radians(angle))-12
                    box=(xx,yy,xx+w,yy+26)
                    if box[0]<X or box[2]>X+W or box[1]<Y or box[3]>Y+H:continue
                    if any(not(box[2]+3<q[0] or box[0]-3>q[2] or box[3]+3<q[1] or box[1]-3>q[3]) for q in occupied):continue
                    found=box;break
                if found:break
            assert found,(b,s,'locator label placement')
            occupied.append(found);d.line((x,y,found[0]+w/2,found[1]+13),fill=COL[c['proposed_status']],width=1)
            d.ellipse((x-4,y-4,x+4,y+4),fill=COL[c['proposed_status']]);d.rectangle(found,fill='white',outline=COL[c['proposed_status']])
            line(s,(found[0]+4,found[1]),20,COL[c['proposed_status']]);symbols.append(c['number'])
        line('Equirectangular locator, not an area map. Natural Earth 1:110m.',(55,655),22)
        pref=[c for c in rows if c['proposed_status']=='preferred'];counts=Counter(provider_family(c) for c in pref);top,n=counts.most_common(1)[0]
        continents=Counter(SHORT[c['continent']] for c in pref);parents=len({c['parent_region'] for c in pref})
        line('SIGNATURE AND DECISION LIMITS',(1280,148),32)
        y=wrap(SPEC[b],(1280,195),2260,28,36,310)
        y=wrap('Shared future referee: slope, 1 km / 4 km relief, complete-segment roughness and Hurst. Class measures above are proposed, not yet calibrated or independently validated.',(1280,y+8),2260,26,34,400)
        y=wrap('Preferred '+str(len(pref))+' / longlist '+str(len(rows))+'; continents '+', '.join(k+':'+str(v) for k,v in sorted(continents.items()))+'. Parent-collapse sensitivity: '+str(parents)+' groups. Largest provider family: '+top+' '+str(n)+'/'+str(len(pref))+'.',(1280,y+8),2260,26,34,490)
        y=wrap('All proposed studies: 50 x 50 km, about 2,500 km2 gross; context 65 x 65 km. Eligible area unknown; zero qualified examples. Target: 7-15 examples, >=10,000 km2 eligible, 3 continents where possible. T6 not invoked.',(1280,y+8),2260,26,34,595)
        wrap('Old footprints remain unchanged. Cross-bank reuse is flagged below. Local geology, core/context boundaries, dated imagery, water, canopy and works still need qualification. No complete-source or calibrated-uncertainty claim.',(1280,y+8),2260,26,34,710)
        line('ALL CANDIDATES   P preferred   R reserve   G gap   X reject',(40,738),28)
        line('SCREENED CONTEXTS   gray = unknown/unavailable',(1820,738),28)
        for i,c in enumerate(rows):
            y=790+i*104
            d.rectangle((40,y,1765,y+100),fill='white' if i%2==0 else '#e8eae4')
            line(str(c['number']).zfill(2),(52,y+8),26)
            line(c['proposed_status'][0].upper() if c['proposed_status']!='reject' else 'X',(105,y+8),26,COL[c['proposed_status']])
            line(c['plate_label'],(150,y+6),28,maxwidth=1550)
            line(c['plate_reason'],(150,y+39),23,maxwidth=1550)
            metadata=SHORT[c['continent']]+' | 50x50 km | '+c['provider_short']+' | '+c['plate_access']+(' | reuse' if c['cross_category_reuse'] else '')
            line(metadata,(150,y+71),22,maxwidth=1550)
        panels=[]
        for idx,cid in enumerate(cat['thumbnails']):
            c=next(c for c in rows if c['candidate_id']==cid);r=grids.get(cid);g=geom[(b,cid)]
            x=1820+(idx%2)*865;y=790+(idx//2)*785
            d.rounded_rectangle((x,y,x+835,y+765),radius=10,fill='white',outline='#bbc3bc',width=2)
            line(str(c['number']).zfill(2)+' '+c['plate_label'],(x+15,y+10),26,maxwidth=800)
            line(f"{c['centre_latlon'][0]:.2f}, {c['centre_latlon'][1]:.2f} | {c['plate_access']}",(x+15,y+45),22,maxwidth=800)
            side=540;ix=x+145;iy=y+88
            d.rectangle((ix,iy,ix+side,iy+side),fill='#d8dadd')
            if r:
                p=a.root/r['coarse_path'];assert sha(p)==r['coarse_sha256']
                with np.load(p) as data:z=data['height_m'];mask=data['numeric_complete']
                assert z.shape==tuple(r['coarse_shape']) and int(mask.sum())==r['complete_coarse_cells']
                display=minimum_filter(mask,size=3,mode='constant',cval=0).astype(bool)
                rgb=render(np.where(mask,z,0),r['display_analysis_spacing_m']/1000,exag=2.0,shade_transfer=(0.,1.));rgb[~display]=(216,218,221)
                h,w=z.shape;points=[(0,0),(w,h)]+g['context']['coarse_pixel_edges']
                xmin=min(p[0] for p in points);xmax=max(p[0] for p in points);ymin=min(p[1] for p in points);ymax=max(p[1] for p in points)
                span=max(xmax-xmin,ymax-ymin);cx=(xmin+xmax)/2;cy=(ymin+ymax)/2;xmin=cx-span/2;ymin=cy-span/2
                scale=side/span
                # Nearest display enlargement only; no terrain resampling or data changes.
                tile=Image.fromarray(rgb).resize((max(1,round(w*scale)),max(1,round(h*scale))),Image.Resampling.NEAREST)
                im.paste(tile,(round(ix-xmin*scale),round(iy-ymin*scale)))
                for role,color in [('context','#008c9e'),('study','#bd2588')]:
                    pts=[(ix+(px-xmin)*scale,iy+(py-ymin)*scale) for px,py in g[role]['coarse_pixel_edges']];d.line(pts+[pts[0]],fill=color,width=3)
                d.rectangle((ix,iy,ix+side,iy+side),outline='#556367',width=1)
                bar=10000/r['display_analysis_spacing_m']*scale
                d.rectangle((ix+15,iy+side-43,ix+160,iy+side-7),fill='white')
                d.line((ix+25,iy+side-15,ix+25+bar,iy+side-15),fill='#172b31',width=5)
                line('10 km grid',(ix+22,iy+side-42),20)
                line('grid N',(ix+side-85,iy+10),20);d.line((ix+side-45,iy+70,ix+side-45,iy+40),fill='black',width=3)
                d.polygon([(ix+side-45,iy+35),(ix+side-51,iy+45),(ix+side-39,iy+45)],fill='black')
                slope=r['numeric_slope_p05_p50_p95_deg'][1]
                caption=f"{r['display_analysis_spacing_m']:.0f} m block means; numeric slope p50 {slope:.2f} deg."
                fraction=100*r['source_valid_cells']/r['source_total_cells']
                cap2=f"Raw numeric coverage {fraction:.1f}%; eligibility unknown."
            else:
                wrap('NO VERIFIED SINGLE GRID FOR THIS PANEL',(ix+35,iy+165),470,28,38,iy+320)
                wrap('Catalogue or retained tile metadata only. No synthetic relief.',(ix+35,iy+300),470,26,36,iy+490)
                caption='Numeric metrics unavailable; not zero.';cap2='Footprint and qualifying core still need evidence.'
            line(caption,(x+15,y+650),22,maxwidth=805)
            line(cap2,(x+15,y+681),22,maxwidth=805)
            line('Source/date: readback or catalogue; acquisition date unbound.',(x+15,y+712),20,maxwidth=805)
            panels.append(dict(candidate_id=cid,numeric_screen=bool(r),coarse_sha256=r['coarse_sha256'] if r else None,study_geodesic_km2=g['study']['geodesic_area_km2'],geometry=g))
        line('Magenta: proposed study. Cyan: proposed context. No qualified core/water/works boundaries exist for these proposals.',(40,2382),24)
        line('House absolute-height tint; light 315/45; 2x shading; fixed transfer 0-1. Gray masks incomplete stencils. Dated imagery unreviewed.',(40,2417),24)
        line('Approve this proposed bank roster, approve with edits, or hold?',(40,2480),42)
        assert symbols==list(range(1,len(rows)+1))
        checks.append(dict(bank_id=b,text_boxes_checked=len(textchecks),locator_numbers=symbols,panel_ids=cat['thumbnails']))
        records.append(dict(bank_id=b,permit=permit['permit'],signature_sha256=sha(sig),catalogue_path=catref['path'],catalogue_sha256=sha(cp),screen_sha256=sha(screenpath),
          candidate_count=len(rows),preferred_count=len(pref),preferred_provider_families=dict(counts),preferred_continents=dict(continents),parent_collapsed_count=parents,
          thumbnail_data=panels,text_boxes=textchecks,display_only=True,dimensions=[3600,2600],qualified=False,author_approved=False,
          limitations=['Numeric contexts are not qualified cores','No dated imagery reviewed','Global catalogue metadata is not a local geomorphology measurement','Acquisition dates and absolute errors unbound','Core/water/works masks absent, no fake overlay drawn']))
        pages.append((b,im))
    # Every page is checked before the first image can be saved.
    save(a.out/'PREFLIGHT.json',dict(passed=True,render=m['render'],checks=checks,worker_sha256=sha(Path(__file__)),manifest_sha256=sha(a.manifest)))
    if m['render']:
        proof=read(a.root/m['static_preflight']);assert proof['passed'] and not proof['render'] and proof['worker_sha256']==sha(Path(__file__))
        for (b,im),rec in zip(pages,records):
            dest=a.out/b;dest.mkdir();op=dest/'ROSTER.png';im.save(op)
            assert op.stat().st_size<=10000000
            with Image.open(op) as reopened:assert reopened.size==(3600,2600) and reopened.mode=='RGB';reopened.verify()
            rec.update(image_path=op.relative_to(a.root).as_posix(),image_sha256=sha(op),image_bytes=op.stat().st_size,worker_sha256=sha(Path(__file__)))
            save(dest/'RENDER.json',rec)
        assert sum(r['image_bytes'] for r in records)<=110000000
    save(a.out/'SCREENING.json',dict(banks=records,scientific_qualification=False,terrain_attempts=0,layouts_saved=len(pages) if m['render'] else 0))

if __name__=='__main__':main()
