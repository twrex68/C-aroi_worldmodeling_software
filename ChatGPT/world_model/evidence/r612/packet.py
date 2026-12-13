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
p=D.parent/'p612/prefix_r1/out'
for role in ('visual','goal'):
    generate('C-016',role,p/'initial.png',p/'ground.png',out/role,out/(role+'.json'))
make(dict(parent=p/'initial.png',candidate=p/'ground.png'),[p/'before.png'],(0,0,641,641),
     out/'visual'/'rank.png',out/'rank.json')

