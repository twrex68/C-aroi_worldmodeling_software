"""Inspect retained source support for a few fine-role sections, not admission."""
import json
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    import rasterio
    from rasterio.warp import transform as warp_coordinates
    assert declared.record()['declaration']['kind']=='earth_reference_data'
    store=Path('F:/LP-terrain/ChatGPT/world_model/evidence')
    masks=store/'he56/maskfix_r1/out/upper_engadine/ROLE_SUPPORT.npz'
    with np.load(masks,allow_pickle=False) as data:
        keys={k:dict(shape=list(data[k].shape),dtype=str(data[k].dtype)) for k in data.files}
    tiles=[]
    for path in sorted((store/'he56/terrain_r1/out').glob('swissalti3d_*/response.bin')):
        with rasterio.open(path) as src:
            xy=[((src.bounds.left+src.bounds.right)/2.,(src.bounds.top+src.bounds.bottom)/2.)]
            lon,lat=warp_coordinates(src.crs,'EPSG:4326',[xy[0][0]],[xy[0][1]])
            tiles.append(dict(path=str(path),**file_identity(path),shape=list(src.shape),
                crs=str(src.crs),transform=list(src.transform),bounds=list(src.bounds),
                spacing_m=list(src.res),centre_lon_lat=[lon[0],lat[0]],
                nodata=src.nodata,provider_tags=src.tags()))
    contracts=[]
    for label,path in [
        ('plateau-development',store/'rb55/plateauadmit_r1/out/wollemi/USE_CONTRACT.json'),
        ('plateau-independent',store/'rb55/plateauadmit_r1/out/grand_mesa/USE_CONTRACT.json'),
        ('alpine-development',store/'rb55/alpineadmit_r1/out/upper_engadine/USE_CONTRACT.json'),
        ('alpine-comparison',store/'rb55/alpineadmit_r1/out/kitzbuhel_alps/USE_CONTRACT.json'),
        ('hill-transition-context',store/'fo59v/binding_r1/out/canterbury_foothills/USE_CONTRACT.json')]:
        value=load_json(path)
        contracts.append(dict(role=label,path=str(path),identity=file_identity(path),
            permitted_uses=value['permitted_uses'],limitations=value['limitations'],
            new_fine_permission=False,source_evidence=value['source_evidence']))
    report=dict(status='FINE_SECTION_SUPPORT_PREPARATION_ONLY',
        native_ground_tiles=tiles,existing_alpine_role_mask=dict(path=str(masks),**file_identity(masks),arrays=keys),
        contracts=contracts,new_acquisitions=0,new_use_permissions=0,new_world_cells=0,
        next='Use complete dry, ice-free, works-screened bedrock sections with original ground support. Review actual sections and native readback before admitting a fine shape comparison. Do not widen existing bank permissions.')
    (a.out/'SOURCE_SUPPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('Retained source support located; no new source use admitted.')


if __name__=='__main__':dispatch(main)
