import argparse,os,sys
from pathlib import Path
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ['root','work','out']:ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
declared.require_inside('lp',[2989,5997,3361,6520],root=Path(os.environ['CEAROI_ROOT']))
out=args.out
out.mkdir()
D=Path(__file__).parent
sys.path.insert(0,str(D.parent.parent/'loop'))
from review_batch import generate
from blind_sheet import make
from PIL import Image
p=D.parent/'p14relief33/prefix_r1/out'
with Image.open(p/'COMPARISON.png') as sheet:
    for i,name in enumerate(('parent','candidate')):
        x=32+i*675
        pair=Image.new('RGB',(640,540))
        pair.paste(Image.open(p/('Prior_NW.png','Rebuilt_NW.png')[i]).crop((0,210,640,430)))
        pair.paste(sheet.crop((x,913,x+640,1233)),(0,220))
        pair.save(out/(name+'.png'))
panels={k:out/(k+'.png') for k in ('parent','candidate')}
for role in ('visual','goal'):
    generate('C-033',role,panels['parent'],panels['candidate'],out/role,out/(role+'.json'))
make(panels,[D.parent/'c00409/candidate_r2/out/F3-UNCHANGED.png'],(0,0,640,540),out/'visual'/'rank.png',out/'rank.json')
