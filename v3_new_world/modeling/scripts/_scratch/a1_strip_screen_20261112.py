"""One source-screening contact; registered caches from every retained fine tile.
Reuse spain_review_screen's house relief, fixed light and image flags. No admission.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import rasterio
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import label
import cearoi_render_v2 as RD
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
south=read(B/'a1_gap_strips_20261111/out/REPORT.json')['sources'];extension=read(B/'a1_extension_evidence_20261112/out/REPORT.json')
south_images=read(B/'a1_strip_images_20261112/out/REPORT.json')['results']
page=Image.new('RGB',(3400,2650),'white');d=ImageDraw.Draw(page)
font=ImageFont.truetype('arial.ttf',26);title=ImageFont.truetype('arial.ttf',38)
d.text((35,20),'A1 Spanish extensions | source screening, no new admission',font=title,fill='black')
d.text((35,75),'North up; EPSG:25830; 25 m DTM; light 315/45, relief x2. Imagery: requested 5 m, dated 2013 / 2016.',font=font,fill='black')
rows=[]
for col,name in enumerate(['campina_cordoba','campina_guadalete']):
    x=35+col*1700
    d.text((x,130),name,font=title,fill='black')
    for kind in ['south','extension']:
        src=next(r for r in (south if kind=='south' else extension['sources']) if r['id']==name)
        path=src['dem_path'] if kind=='south' else src['path'];digest=src['dem_sha256'] if kind=='south' else src['sha256']
        assert sha(R/path)==digest
        with rasterio.open(R/path) as ds:z=ds.read(1);t=ds.transform;valid=ds.read_masks(1)>0;crs=ds.crs
        h,w=z.shape;photo=np.zeros((h,w,3),np.uint8);coverage=np.zeros((h,w),bool);dark=coverage.copy();bright=coverage.copy();used=[]
        for imrow in [r for r in (south_images if kind=='south' else extension['images']) if r['source']==name and 'path' in r]:
            assert sha(R/imrow['path'])==imrow['sha256']
            with Image.open(R/imrow['path']) as im:rgb=np.asarray(im.convert('RGB'))
            ih,iw=rgb.shape[:2];ch,cw=ih//5,iw//5
            rr=round((t.f-imrow['bounds_utm'][3])/25);cc=round((imrow['bounds_utm'][0]-t.c)/25)
            assert rgb.shape==(ch*5,cw*5,3) and not coverage[rr:rr+ch,cc:cc+cw].any()
            maximum=rgb.max(axis=2);labs,n=label(maximum<55);sizes=np.bincount(labs.ravel());coherent=sizes>=40;coherent[0]=False
            dest=(slice(rr,rr+ch),slice(cc,cc+cw))
            photo[dest]=rgb.reshape(ch,5,cw,5,3).mean(axis=(1,3)).astype('uint8')
            coverage[dest]=(maximum>=5).reshape(ch,5,cw,5).all(axis=(1,3))
            dark[dest]=coherent[labs].reshape(ch,5,cw,5).any(axis=(1,3))
            bright[dest]=(maximum>=200).reshape(ch,5,cw,5).any(axis=(1,3));used.append(imrow)
        p=O/(name+'_'+kind+'.npz');np.savez_compressed(p,photo=photo,coverage=coverage,dark=dark,bright=bright)
        row=dict(id=name+'_'+kind,source=name,kind=kind,grid_path=path,grid_sha256=digest,shape=[h,w],transform=list(t),crs=crs.to_string(),cache=str(p.relative_to(R)),cache_sha256=sha(p),images=used,covered_km2=int(coverage.sum())/1600)
        rows.append(row)
        terrain=RD.render(z,.025,exag=2,shade_transfer=(0.,1.))
        if kind=='extension' and name=='campina_cordoba':
            pw,ph=485,1440;positions=[(x,1090),(x+550,1090)]
            d.text((x,1040),'West strip: relief / PNOA2013',font=font,fill='black')
        else:
            pw,ph=1600,323;y=210 if kind=='south' else 1160
            positions=[(x,y),(x,y+395)]
            d.text((x,y-36),('South strip' if kind=='south' else 'North strip')+': relief above, imagery below',font=font,fill='black')
        for pic,(px,py) in zip([terrain,photo],positions):
            page.paste(Image.fromarray(pic).resize((pw,ph),Image.Resampling.LANCZOS),(px,py));d.rectangle((px,py,px+pw,py+ph),outline='black',width=2)
            scale=round(pw*5000/(w*25));d.line((px,py+ph+15,px+scale,py+ph+15),fill='black',width=5);d.text((px+scale+12,py+ph),'5 km',font=font,fill='black')
        tx=x+1100 if pw==485 else x;ty=1120 if pw==485 else (990 if kind=='south' else 1990)
        d.text((tx,ty),f'W {t.c:.1f} / N {t.f:.1f}',font=font,fill='black')
        d.text((tx,ty+40),f'Fine coverage: {row["covered_km2"]:.3f} km2',font=font,fill='black')
d.text((1735,2180),'Source heights unchanged. Review context only.',font=font,fill='black')
d.text((1735,2225),'Broad mosaics may be held conservatively.',font=font,fill='black')
d.text((1735,2270),'Dark/bright flags are ambiguity screens, not cover classes.',font=font,fill='black')
d.text((1735,2315),'IGN/CNIG and contributing administrations.',font=font,fill='black')
d.text((1735,2360),'PNOA LiDAR DTM and dated PNOA imagery; CC BY 4.0 scne.es.',font=font,fill='black')
d.text((35,2590),'Current admitted A1: 7,559.235 km2. Gap: 214.765 km2 before selection losses. No heights modified or Cëaroi terrain generated.',font=font,fill='black')
p=O/'screening_contact.png';page.save(p)
(O/'REPORT.json').write_text(json.dumps(dict(results=rows,plate=str(p.relative_to(R)),plate_sha256=sha(p),layouts=1,newly_admitted_km2=0),indent=2)+'\n',encoding='utf-8')
print('Saved screening contact and four registered caches',flush=True)
