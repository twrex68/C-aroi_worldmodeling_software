"""Read only the rr46 selection and keep all diagnostic outputs inside this owner."""
import argparse, csv, hashlib, json, os, sys, traceback, zipfile
from pathlib import Path
from collections import Counter, defaultdict

parser = argparse.ArgumentParser()
for key in ('root','work','out'):
    parser.add_argument('--'+key,type=Path,required=True)
args=parser.parse_args()
out=args.out
out.mkdir()
def failure(kind,value,tb):
    (out/'FAILURE.txt').write_text(''.join(traceback.format_exception(kind,value,tb)),encoding='utf8')
sys.excepthook=failure
import numpy as np
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
D=Path(__file__).parent
EV=D.parent
store=Path('F:/LP-terrain')
root=Path(os.environ['CEAROI_ROOT'])
job=out.parent.name.split('_')[0]
declared.require_inside('lp',[0,0,7572,8192],root=root)
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def write(name,obj):
    (out/name).write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False),encoding='utf8')
def check(path,sha):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=sha:
            raise ValueError(path)
    return path
def table(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
receipt=read(EV/'rr46/final_r1/out/VERIFIED.json')
doc=read(check(store/receipt['index'],receipt['identity']['sha256']))
P=doc['production_readbacks']
B=doc['build_summaries']
products={r['relative_file']:r for r in table(check(store/doc['products'],
    'fbbed9f76a110ea3c3d777601828c2beab85cff951bbee7f8f6d09b5d8ea764f'))}
assert len(products)==15262
coverage=table(check(store/doc['land_coverage_table'],'759b4f5b00861270053885b2f707e1db8c67027a7db370a62cca705b99447be3'))
expected={r['block']:int(r['distinct_50m_dry_samples']) for r in coverage if int(r['distinct_50m_dry_samples'])}
assert len(expected)==307 and sum(expected.values())==485628878

def verified(name):
    return check(store/name,products[name]['sha256'])
def inventory():
    lookup=Registry(str(root)).check(dict(bbox=[0,0,7572,8192]))
    write('lookup.json',lookup)
    plain={}
    selected=set()
    for k in ('plain_interiors','meridional_plain_interiors'):
        idx=read(verified(P[k]['index']))
        selected.update(Path(x).stem for x in idx['immutable_manifests'])
    blobs={Path(k).parents[2].as_posix():k for k in products if k.endswith('.bin')}
    for name,b in B.items():
        if not (name.startswith(('coastal-plain-','coastal-catchments-','inland-plain-')) or name in selected):
            continue
        for row in read(verified(b['catalog'])):
            key=row['tile']
            assert key not in plain
            path=row.get('receiver_and_restart') or blobs['restart/'+row['block'].replace('/','-')+'/'+key]
            plain[key]=dict(path=path,source=row.get('source_tile'),block=row['block'],
                            count=row['dry_samples'],area=row['dry_area_km2'],grid=row['frame'])
    east=read(check(EV/P['eastern_plain_coastal_joins']['ownership'],
        'cbdd055299a872033a2f97687325d82ec29a523a1bf29d736ce64a4e9e3e3cc8'))['sites']
    for key,r in east.items():
        for i,t in enumerate(r['terrain']):
            if t.startswith('restart/'):
                path=t[:-4]+'.npz'
            elif 'eastern-coastal-joins' in t:
                path='restart/'+t[8:-4]+'.npz'
            else:
                path='restart/'+t.split('/')[1]+'/'+Path(t).stem.removesuffix('-50m')+'/terrain.npz'
            plain[key+'#'+str(i)]=dict(path=path,source=key,block=r['block'],
                count=r['dry_samples'] if i==0 else 0,area=r['dry_area_km2'] if i==0 else 0)
    write('plain.json',plain)
    islands={}
    for name in P['plateau_islands']['indexes']:
        for row in read(verified(name))['selected']:
            islands[row['island']]=row
    assert {r['terrain'] for r in islands.values()}=={r['terrain'] for r in P['plateau_islands']['selected']}
    write('islands.json',islands)
    other=[]
    for path,r in products.items():
        if not path.startswith('restart/') or not path.endswith(('.npz','.bin')):continue
        if r['release'] in ('24-74-coast-001','24-74-inland-bank-001') or (
            any(tag in path for tag in ('/35-65-v4/','/35-55-v1/','/19-63-v11/','/22-53-f27349b0d473/',
              '/43-32-717382a1965c/','/16-25-ls45-29c10499d2bf/','/19-58-and-19-59-ordinary-025296396fae/',
              '/north-arm-v2/','/river-banks-v1/','/ink-10-v2/','/ink-06-07-v3/','/2d691658d57c/','/P9/','/eastern-waterways/'))
            and not any(word in path for word in ['pregrade','geography','native-inputs'])):
            other.append(path)
    write('other.json',other)
    seen={}
    files=[r['path'] for r in plain.values()]+other+[r['drainage'] for r in islands.values()]
    assert len(set(files))==len(files)
    with (out/'readback.jsonl').open('x') as log:
        for k in files:
            path=verified(k)
            with zipfile.ZipFile(path) as z:
                names=tuple(z.namelist())
                if names not in seen:
                    fields={}
                    for name in names:
                        with z.open(name) as f:
                            version=np.lib.format.read_magic(f)
                            shape,_,dtype={(1,0):np.lib.format.read_array_header_1_0,(2,0):np.lib.format.read_array_header_2_0}[version](f)
                            fields[name[:-4]]=[shape,str(dtype)]
                    seen[names]=[k,fields]
                    write('types.json',list(seen.values()))
            print(json.dumps([k,path.stat().st_size]),file=log,flush=True)
    write('index.json',dict(files=len(files),plain=sum(r['count'] for r in plain.values()),
        islands=sum(r['samples'] for r in islands.values()),types=len(seen)))
if job=='inventory':
    inventory()
