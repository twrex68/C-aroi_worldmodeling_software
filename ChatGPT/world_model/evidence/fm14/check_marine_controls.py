"""Read back accepted sea controls without constructing interim shore polygons."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import numpy as np
    from PIL import Image
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
    folder=a.root/'Review/overlays and ai output/LP_suitability_review_20261018'
    rows=[];masks=[];identities=[]
    for sea,name in (('Libera','P1c_libera_boundary_registration.json'),('Kunis','P1e_kunis_boundary_registration.json')):
        source=folder/name;doc=read(source);fill=doc['candidate_fill'];mask=a.root/fill['mask_path']
        for path,digest in ((mask,fill['mask_sha256']),(a.root/doc['plate_path'],doc['plate_sha256']),
                            (a.root/doc['registration']['world_source'],doc['registration']['world_source_sha256'])):
            actual=sha(path);assert actual==digest,path
            identities.append(dict(path=path.relative_to(a.root).as_posix(),sha256=actual,bytes=path.stat().st_size))
        identities.append(dict(path=source.relative_to(a.root).as_posix(),sha256=sha(source),bytes=source.stat().st_size))
        with Image.open(mask) as image:
            raw=np.asarray(image.convert('L'));assert set(np.unique(raw))<={0,255};m=raw!=0
        assert int(m.sum())==fill['water_pixel_count']
        assert not (m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any())
        yy,xx=np.nonzero(m);reg=doc['registration']
        bbox=[int(xx.min()+reg['translation_world_x']),int(yy.min()+reg['translation_world_y']),
              int(xx.max()+reg['translation_world_x']),int(yy.max()+reg['translation_world_y'])]
        assert bbox==fill['bbox_world_xyxy']
        rows.append(dict(sea=sea,pixels=int(m.sum()),shape=list(m.shape),world_bbox=bbox,accepted_source_map_only=True))
        masks.append(m)
    assert masks[0].shape==masks[1].shape and not np.any(masks[0]&masks[1])
    target=a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/first_build_target_registration_20261109'
    registration=read(target/'READBACK.json')
    assert sha(a.root/registration['image'])==registration['image_sha256']
    assert sha(target/'registration.npz')==registration['payload_sha256']
    assert registration['terminal_shares_region_with']==['Palan Sea']
    snapshot=a.root/read(folder/'P1e_kunis_boundary_registration.json')['source_snapshot']
    assert sha(snapshot)==read(folder/'P1e_kunis_boundary_registration.json')['source_sha256']
    for path in (target/'READBACK.json',target/'registration.npz',a.root/registration['image'],snapshot):
        identities.append(dict(path=path.relative_to(a.root).as_posix(),sha256=sha(path),bytes=path.stat().st_size))
    report=dict(passed=True,seas=rows,overlap_pixels=0,terminal_water='Palan Sea',inputs=identities,
        final_shore_polygon_constructed=False,layout_created=False,
        blocking_author_decision='P1f: Hold for final shoreline (recommended), AUTHOR_DECISION_QUEUE.md.',
        next='Bind final shoreline after coastal/fjord work; preserve separate Minith topology and all accepted cut controls.',
        limitations=['Checks accepted source-map masks, not native coast accuracy or eligible marine area.',
            'The original red-only image was not snapshotted; do not claim it matches the later red/yellow source.',
            'No bathymetry generated, shelf break selected or final coast promoted.'])
    (a.out/'MARINE_CONTROLS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'ERROR.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
