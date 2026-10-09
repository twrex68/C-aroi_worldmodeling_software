"""Package authored specifications; palette board, not a terrain render."""
from pathlib import Path
import json, sys, textwrap, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[3]
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / 'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV

NOTES = [
    'Africa atlas: warm/cool hypsometry, integrated ocean relief, delicate drainage.',
    'Africa relief: coherent tributary networks; green lowlands against pale uplands.',
    'Raised survey sheet: tactile landforms and restrained underlying cartography; sheet shadow not adopted.',
    'Neutral Alps: fine sculptural ridge detail, copper/stone land and quiet teal water.',
    'Monterey bathymetry: branching submarine canyons and depth-following contour lines.',
    'Southern-ocean bathymetry: ridges and fracture-zone structure under a blue depth field.',
    'Arctic bathymetry: pale shelves against clear basin and ridge structure.',
    'Global relief: continuous land/seafloor treatment; readable whole-world silhouette.',
    'Norwegian Sea: restrained depth bands and isolines; thematic arrows separate from base map.',
    'Caribbean/Gulf: matte copper land, teal seabed, sculpted submarine slope detail.',
    'Alabama: strong branching drainage and elevation bands; oblique sheet effect optional only.',
    'Oblique Europe: strong material separation and relief; perspective not adopted for main map.',
    'Europe elevation atlas: green/yellow/rust height progression and clear blue drainage.',
    'Sculpted island close-up: strong ridge lighting and fine contour texture; aesthetic reference only.',
    'European physical atlas: balanced cartographic hierarchy and muted highland colours.',
    'Georgia poster: regional elevation colour progression and dissected plateau margins.',
    'Greenland below ice: bed relief as a separate quantity from ice surface.',
    'Greenland ice surface: quiet white ice and sparse surface contours; no bed relief substitution.',
    'Greenland bed/thickness pair: distinct variables and independent colour legends.',
    'Himalaya illustration: dramatic grazing light and tactile surface; blur not adopted.',
    'Neutral India: pale plains, warm folded mountain masses and teal water.',
    'Island topo/bathy: land and submarine volcanic structure in a common frame.',
    'Kansas poster: subtle plains relief remains visible within a strong elevation progression.',
    'Global bathymetry: cohesive cyan sea, pale land and broad ridge system readability.',
    'North Atlantic globe: seafloor ridges and shelves retain prominence at large scale.',
    'Minnesota poster: lakes contrast with saturated relief; elevation is cartographic colour.',
    'Relief illustration: warm ridge structure with green plains and luminous blue water.',
    'Madagascar elevation map: compact, explicit hypsometric legend; clear island outline.',
    'Wisconsin poster: dissection and glacial-looking texture visible within height colours.',
    'Africa physical map: subdued land palette and restrained drainage/label hierarchy.',
    'Oregon poster: prismatic height progression and strong mountain/plains contrast.',
    'Pennsylvania poster: parallel folded ridges and fine relief dominate the map.',
    'Labelled seafloor: named submarine forms; relief, depths and labels treated separately.',
    'South America: natural-looking continental mass with clear drainage and mountain spine.',
    'Historical Africa atlas: muted physical colours and readable typographic furniture.',
    'Texas poster: plains and escarpments legible through colour and fine shadow.',
    'NE Atlantic bathymetry: ridges, deep channels and continental shelf in continuous relief.',
    'Illustrated mountain map: ridge/valley shading and contour/label density as aesthetic cues.',
    'Greenland topo/bathy: shared spatial frame with explicit depth/elevation legend.',
    'US relief: natural elevation tints, detailed landforms and clear lakes/rivers.',
    'Washington poster: prismatic ranges, dissected valleys and quiet plateau interiors.'
]

def font(size, bold=False, italic=False):
    name = 'arialbi.ttf' if bold and italic else 'arialbd.ttf' if bold else 'ariali.ttf' if italic else 'arial.ttf'
    return ImageFont.truetype('C:/Windows/Fonts/' + name, size)

def wrap(draw, text, xy, max_width, f, fill, leading):
    x,y = xy
    line = ''
    for word in text.split():
        proposed = (line + ' ' + word).strip()
        if draw.textlength(proposed,font=f)>max_width and line:
            draw.text((x,y),line,font=f,fill=fill)
            y += leading
            line=word
        else:
            line=proposed
    if line:
        draw.text((x,y),line,font=f,fill=fill)
    return y+leading

def rgb(h):
    return np.array([int(h[i:i+2],16)/255 for i in (1,3,5)])

def decode(s):
    return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)

def encode(s):
    return np.where(s<=.0031308,s*12.92,1.055*np.maximum(s,0)**(1/2.4)-.055)

def ramp_image(colours, w, h):
    c=decode(np.array([rgb(s) for s in colours]))
    axis=np.linspace(0,len(c)-1,w)
    lin=np.stack([np.interp(axis,np.arange(len(c)),c[:,j]) for j in range(3)],-1)
    pixels=np.round(np.clip(encode(lin),0,1)*255).astype('uint8')
    return Image.fromarray(np.repeat(pixels[None,:,:],h,axis=0))

def main():
    cfg_path=BASE/'styles_v1.json'
    guide=BASE/'STYLE_GUIDE.md'
    ref_path=BASE/'reference_review_v3/report.json'
    cfg=json.loads(cfg_path.read_text(encoding='utf-8'))
    refs=json.loads(ref_path.read_text(encoding='utf-8'))['inputs']
    assert len(refs)==len(NOTES)==41
    for style in cfg['styles']:
        assert len(style['land_hex'])==len(cfg['shared']['elevation_breaks_m'])
        assert len(style['ocean_hex'])==len(cfg['shared']['depth_breaks_m'])
        assert abs(sum(x[2] for x in style['lighting']['lights'])-1)<1e-8
        assert abs(sum(style['lighting']['scale_weights'])-1)<1e-8
        assert set(style['reference_ids'])<=set(x['id'] for x in refs)
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=BASE/'design_board_v2')
    out=parser.parse_args().out.resolve()
    out.mkdir(exist_ok=False)
    im=Image.new('RGB',(1800,1220),'#F1F0EB')
    d=ImageDraw.Draw(im)
    d.text((46,28),'THREE WAYS TO DRAW THE LAND',font=font(38,True),fill='#243B42')
    d.text((48,80),'41 supplied references  /  palette and graphic-treatment proposals  /  23 September 2026',font=font(21),fill='#586B6C')
    descriptors=[
        ('Calm, detailed, natural-looking','Sage lowlands, warm uplands, cool summits. Balanced terrain and sea relief for the main atlas.'),
        ('Tactile, sculptural, restrained','Sandstone and copper against petrol-blue water. Shape and light emphasize the terrain.'),
        ('Vivid, precise, highly legible','Green through amber and coral to violet. A strong elevation key and crisp drainage detail.')]
    for i,s in enumerate(cfg['styles']):
        x=36+i*588
        d.rounded_rectangle((x,128,x+552,1124),radius=18,fill=s['paper_hex'])
        d.rounded_rectangle((x,128,x+552,142),radius=5,fill=s['coast_hex'])
        d.text((x+24,158),f'0{i+1}',font=font(23,True),fill=s['coast_hex'])
        y=wrap(d,s['name'],(x+24,195),504,font(31,True),s['text_hex'],38)
        d.text((x+24,y+9),descriptors[i][0],font=font(21,False,True),fill=s['text_hex'])
        wrap(d,descriptors[i][1],(x+24,309),504,font(21),s['text_hex'],29)
        d.text((x+24,413),'LAND  /  LOW TO HIGH',font=font(17,True),fill=s['text_hex'])
        im.paste(ramp_image(s['land_hex'],504,64),(x+24,445))
        d.text((x+24,520),'Fixed elevation colours; not vegetation or snow.',font=font(17),fill=s['text_hex'])
        d.text((x+24,571),'SEA  /  SHALLOW TO DEEP',font=font(17,True),fill=s['text_hex'])
        im.paste(ramp_image(s['ocean_hex'],504,64),(x+24,603))
        d.text((x+24,678),'Depth colour; relief comes from the bed surface.',font=font(17),fill=s['text_hex'])
        d.text((x+24,731),'LINEWORK & TYPE',font=font(17,True),fill=s['text_hex'])
        d.line([(x+27,774),(x+128,774)],fill=s['river_hex'],width=3)
        d.text((x+144,759),'Watercourse',font=ImageFont.truetype('C:/Windows/Fonts/timesi.ttf',25) if i<2 else font(23,False,True),fill=s['river_hex'])
        d.line([(x+27,817),(x+128,817)],fill=s['linework']['contour_hex'],width=1+i//2)
        d.text((x+144,802),'Index contour',font=font(23),fill=s['linework']['contour_hex'])
        d.text((x+27,855),'R A N G E   N A M E',font=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',24) if i<2 else font(22,True),fill=s['text_hex'])
        lights=s['lighting']['lights'][0]
        d.text((x+24,918),f'Key light {lights[0]} deg / {lights[1]} deg',font=font(20,True),fill=s['text_hex'])
        wrap(d,s['linework']['land_contours'],(x+24,955),504,font(20),s['text_hex'],27)
        label=['MAIN ATLAS','RELIEF PLATES','ELEVATION STUDIES'][i]
        d.text((x+24,1071),label,font=font(17,True),fill=s['coast_hex'])
        (out/f'{s["id"]}_prompt.txt').write_text(s['prompt']+'\n',encoding='utf-8')
    d.text((48,1150),'Palette positions are equally spaced samples, not a proportional elevation legend. No terrain is depicted here.',font=font(19),fill='#586B6C')
    d.text((48,1180),'Exact metre anchors, rendering rules and reusable prompts: STYLE_GUIDE.md + styles_v1.json',font=font(19),fill='#586B6C')
    im.save(out/'STYLE_COMPARISON.png')
    index=['# Reference index: all 41 supplied images','',
           'IDs follow the successful contact-sheet generation `reference_review_v3`. All images reviewed on contact sheets; eight key examples also inspected individually at larger display size. Dimensions and source SHA-256 hashes are in that generation’s report.','',
           '| ID | Filename | Visual contribution |','|---|---|---|']
    for r,note in zip(refs,NOTES):
        index.append(f'| {r["id"]} | `{Path(r["path"]).name}` | {note} |')
    (out/'REFERENCE_INDEX.md').write_text('\n'.join(index)+'\n',encoding='utf-8')
    inp=[dict(path=PV.rel(p),sha256=PV.sha256(p),via='authored specification or reference inventory') for p in (cfg_path,guide,ref_path)]
    rep=dict(producer=Path(__file__).name,authority=cfg['authority'],purpose='Three style proposals and reusable array-rendering specifications',status='proposal; palette board only, no terrain rendered',inputs=inp,parameters=dict(board_px=[1800,1220],palette_interpolation='linear RGB; equal spacing of anchors for display board only'),seeds='none; deterministic',validation=dict(style_count=3,references=41,palette_lengths='pass',light_and_scale_weights='sum to one',reference_ids='all valid'))
    (out/'report.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False),encoding='utf-8')
    PV.write_provenance(out,dict(why=dict(authority=cfg['authority'],reason=rep['purpose'],requested_by='author via Codex'),run=dict(command=sys.argv,cwd=str(Path.cwd()),return_code=0),code=PV.code_record(Path(__file__)),inputs=inp,freeze=None,seeds={},parameters=rep['parameters'],environment=PV.environment(),outputs=PV.files_of(out),producer_report=rep,note='ChatGPT outputs are outside tracked wrapper discovery roots; this producer explicitly writes the standard sidecar.'))
    print(str(out))

if __name__=='__main__':
    main()

