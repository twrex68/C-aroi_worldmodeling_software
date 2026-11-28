"""Review and publish the completed 31-island valley refinement census."""
import os
from pathlib import Path

from PIL import Image, ImageDraw
from world_model.evidence.is35.catalogue import install
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    rows=[];sources={};views=[]
    requested=load_json(EV/'iv35/SITES.json')['sites']
    for file in sorted((EV/'iv35').glob('check_r*/out/CHECK.json')):
        report=load_json(file)
        if report['variant']!='ceedc62148':
            continue
        sources[str(file.relative_to(EV))]=file_identity(file)
        for site in report['sites']:
            assert site['status']=='PHYSICAL_PASS' and not site['holds']
            assert site['island'] in requested
            rows.append(site)
            views.append((site['island'],file.parent/site['matched_native_view']))
    assert len(rows)==len(set(s['island'] for s in rows))==len(requested)==31
    if args.out.parent.name.startswith('review_'):
        canvas=Image.new('RGB',(5*370,7*350),(245,244,237))
        draw=ImageDraw.Draw(canvas)
        for i,(code,path) in enumerate(sorted(views)):
            with Image.open(path) as im:
                assert im.width==740 and im.height<=310
                refined=im.crop((370,0,740,im.height))
                canvas.paste(refined,((i%5)*370,(i//5)*350+25))
            draw.text(((i%5)*370+8,(i//5)*350+5),code,fill=(25,35,25))
        canvas.save(args.out/'31-refined-island-native-windows.png')
        write(args.out/'REVIEW.json',dict(status='PASS',sites=[s['island'] for s in rows],
            image='31-refined-island-native-windows.png',sources=sources))
        return
    acceptance=load_json(HERE/'ISLAND_REVIEW.json')
    assert set(acceptance['reviewed'])==set(requested) and acceptance['native_windows_inspected']
    install(args,dict(reviewed=requested,readback=list(sources)),
            dict(sites=rows,variant='ceedc62148',registry=declared.record()['registry_sha256']),sources)

if __name__=='__main__':dispatch(main)
