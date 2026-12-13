import argparse,os,sys
from pathlib import Path
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ['root','work','out']:ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
declared.require_inside('lp',[1530,1411,2042,2505],root=Path(os.environ['CEAROI_ROOT']))
out=args.out
out.mkdir()
D=Path(__file__).parent
sys.path.insert(0,str(D.parent.parent/'loop'))
from review_batch import generate
from blind_sheet import make
p=D.parent/'reach30/build_r1/out'
for role in ('visual','goal'):
    generate('C-030',role,p/'Prior_NW.png',p/'Rebuilt_NW.png',out/role,out/(role+'.json'))
make(dict(parent=p/'Prior_NW.png',candidate=p/'Rebuilt_NW.png'),[p/'Prior_SE.png',p/'Rebuilt_SE.png'],(0,0,875,765),
     out/'visual'/'rank.png',out/'rank.json')









