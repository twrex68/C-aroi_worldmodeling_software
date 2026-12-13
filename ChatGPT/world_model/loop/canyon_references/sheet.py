"""Make the one-page ODT and reference summary from saved profiles. No simulation."""
import json,zipfile,hashlib
from collections import defaultdict
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from sources import D,sites
from measure import stats
def read(p):return json.loads(p.read_bytes())
def run():
    docs={s:read(D/f'{s}-measurements.json') for s in sites}
    cal=[r for s,doc in docs.items() if not doc['heldout'] for r in doc['reaches'].values() if len(r['sections'])>=3]
    cuts=np.quantile([r['summary']['width_depth']['p10_p50_p90'][1] for r in cal],[1/3,2/3])
    bins=['Sharp / narrow','Intermediate','Broad']; groups={};records={}
    for site,doc in docs.items():
        for name,r in doc['reaches'].items():
            ratio=r['summary']['width_depth']['p10_p50_p90'][1]
            group=bins[np.searchsorted(cuts,ratio)]
            records[site,name]=group
            if doc['heldout'] or len(r['sections'])<3:continue
            m=groups.setdefault(group,defaultdict(list));m['reaches'].append(site+' / '+name)
            for sec in r['sections']:
                for k in ['width','relief']:m[k+'_m'].append(sec[k])
                m['width_depth'].append(sec['width']/sec['relief'])
                for bank in sec['banks']:
                    m['wall_deg'].append(bank['wall_deg']);m['bench_width_m'].extend(v[0] for v in bank['bench'])
            for key,arr in r['network_samples'].items():m[key].extend(arr)
            m['junction_deg'].extend(j['angle_deg'] for j in r['junctions'])
    summary={'reach_median_width_depth_cutoffs':cuts.tolist(),'types':{g:{k:stats(v) if k!='reaches' else v for k,v in m.items()} for g,m in groups.items()}}
    (D/'TYPES.json').write_text(json.dumps(summary,indent=2))
    W,H=1590,1130;im=Image.new('RGB',(W,H),'#f8f6ef');d=ImageDraw.Draw(im);dark='#172f32';teal='#026c68'
    def txt(x,y,s,size=21,b=False,c=dark):
        d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),size),fill=c)
    txt(42,22,'TERRAIN REVIEW     /     CANYON FAMILY                                      EARTH REFERENCE SET     •     10 DECEMBER 2026',20,True,teal)
    txt(40,52,'Which canyon reaches should guide the next comparison?',42,True)
    txt(42,112,'Five 10 km windows in four parks. Blue lines mark measured inner-rim sections. All maps use the candidate’s 50 m scale and lighting.',21)
    chosen=[('grand','Phantom Creek','Grand Canyon'),('bryce','Campbell Creek','Bryce Canyon'),('salt','Salt Creek','Canyonlands'),('canyonlands','Green River','Canyonlands'),('dinosaur','Yampa River','Dinosaur')]
    for i,(site,name,park) in enumerate(chosen):
        x=42+i%3*515;y=164+i//3*376
        rs=docs[site]['reaches'][name];t=rs['summary'];arr=Image.open(D/f'{site}-relief.png').convert('RGB')
        a=ImageDraw.Draw(arr)
        for sec in rs['sections']:
            a.line([tuple(b['rim']) for b in sec['banks']],fill='#008694',width=1)
        # Draw window square, unwarped. All panels use the same enlargement.
        im.paste(arr.resize((268,268),Image.Resampling.NEAREST),(x,y+50))
        txt(x,y,f'{i+1:02d}   {park}',24,True)
        txt(x,y+28,name,19)
        side=x+279
        label=records[site,name] if i<3 else ('Context only' if i==3 else 'Held out')
        for j,st in enumerate([label,str(len(rs['sections']))+' sections','Median width',f"{t['width_m']['p10_p50_p90'][1]:,.0f} m",'Mean-bank relief¹',f"{t['relief_m']['p10_p50_p90'][1]:,.0f} m"]):
            txt(side,y+56+j*31,st,18,j in [0,3,5],teal if j==0 else dark)
        lon,lat=sites[site];txt(x,y+324,f'{lat:.3f}° N    {abs(lon):.3f}° W',17)
        d.line((side,y+275,side+53,y+275),fill=dark,width=3);txt(side,y+282,'2 km    ↑ N',16)
    x,y=1072,540;txt(x,y,'Where the windows lie',24,True);txt(x,y+32,'Western United States   /   NAD83',18)
    def xy(lon,lat):return (x+35+(lon+113)*64,y+247-(lat-36)*38)
    # Graticule locator; numbered callouts offset around the two Canyonlands windows.
    for lon in range(-113,-108):
        xx,_=xy(lon,36);d.line((xx,y+66,xx,y+249),fill='#c2c9be');txt(xx-17,y+252,f'{-lon}°W',13)
    for lat in range(36,42):
        _,yy=xy(-113,lat);d.line((x+32,yy,x+326,yy),fill='#c2c9be');txt(x+330,yy-8,f'{lat}°N',13)
    for i,(s,_,_) in enumerate(chosen):
        xx,yy=xy(*sites[s]);d.ellipse((xx-4,yy-4,xx+4,yy+4),fill=teal);txt(xx+(8 if i!=3 else -22),yy-12,str(i+1),18,True)
    txt(x,y+288,'01–04   Comparison windows',18);txt(x,y+314,'05         Whole reaches withheld',18)
    d.line((42,904,1546,904),fill=teal,width=2)
    txt(42,920,'Reading the sheet',23,True)
    txt(42,956,'¹ Median of section relief. Each section averages the two crest-to-dry-toe rises. Mapped water and works are excluded from bank measures.',19)
    txt(42,985,'Types rank reached inner rims by median width / relief. Two calibration reaches per type. The single Green River section is context only.',19)
    txt(42,1015,'Shading shows terrain under fixed oblique light. Above 900 m the palette is constant. No water depth is implied. Source: USGS 3DEP, NHD and TNM roads.',18)
    txt(42,1062,'Decision requested     Approve these comparisons, or name a reach to replace. Terrain release and go-live are separate decisions.',21,True,teal)
    im.save(D/'REFERENCE-SHEET.png')
    # A single A3 landscape page with a fixed physical image frame.
    ns='xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" xmlns:xlink="http://www.w3.org/1999/xlink"'
    mime='application/vnd.oasis.opendocument.text'
    with zipfile.ZipFile(D/'CANYON-REFERENCE-APPROVAL.odt','w') as od:
        od.writestr('mimetype',mime)
        od.writestr('styles.xml',f'<office:document-styles {ns} office:version="1.2"><office:automatic-styles><style:page-layout style:name="Layout"><style:page-layout-properties fo:page-width="42cm" fo:page-height="29.7cm" style:print-orientation="landscape" fo:margin="0.5cm"/></style:page-layout></office:automatic-styles><office:master-styles><style:master-page style:name="Standard" style:page-layout-name="Layout"/></office:master-styles></office:document-styles>')
        od.writestr('content.xml',f'<office:document-content {ns} office:version="1.2"><office:body><office:text><text:p><draw:frame draw:name="Reference sheet" text:anchor-type="as-char" svg:width="39.5cm" svg:height="28.07cm"><draw:image xlink:href="Pictures/panels.png" xlink:type="simple" xlink:show="embed" xlink:actuate="onLoad"/><svg:desc>Four-park canyon reference approval sheet with locator, sections, scales and holdout.</svg:desc></draw:frame></text:p></office:text></office:body></office:document-content>')
        od.write(D/'REFERENCE-SHEET.png','Pictures/panels.png')
        od.writestr('META-INF/manifest.xml','<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2">'+''.join(f'<manifest:file-entry manifest:full-path="{p}" manifest:media-type="{m}"/>' for p,m in [('/',mime),('styles.xml','text/xml'),('content.xml','text/xml'),('Pictures/panels.png','image/png')])+'</manifest:manifest>')
if __name__=='__main__':run()

