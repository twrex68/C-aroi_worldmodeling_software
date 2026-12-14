import argparse,os,sys
from pathlib import Path
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ['root','work','out']:ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
declared.require_inside('lp',[4048,3744,4113,3764],root=Path(os.environ['CEAROI_ROOT']))
out=args.out
out.mkdir()
D=Path(__file__).parent
sys.path.insert(0,str(D.parent.parent/'loop'))
from review_batch import generate
from blind_sheet import make
p=D.parent/'e024rills45/build_r3/out'
panels=dict(parent=D.parent/'e024grade44/build_r3/out/Level_Rebuilt_NW_Network.png',candidate=p/'Level_Rebuilt_NW_Network.png')
for role in ('visual','goal'):
    generate('C-045',role,panels['parent'],panels['candidate'],out/role,out/(role+'.json'))
make(panels,[D.parent/'c00409/candidate_r2/out/F3-UNCHANGED.png'],(0,0,641,641),out/'visual'/'rank.png',out/'rank.json')
