"""Register the two verified island terminals, both painted cuts and Minith on one map."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
import cearoi_world_stitch_lib_v1 as tiles
from world_model.marine_connectivity import ordered_water_path

D = Path(__file__).resolve().parent
E = D.parent
ROOT = E.parents[2]
sys.path.insert(0,str(E/'nj21'))
from join import inventoried, output, save, read

ANCHOR = (1370,2177)
SEAS = ('Libera','Kunis')


def build_inputs():
    sources = inventoried(E/'fm14','marine_r1/out/MARINE_CONTROLS.json')['inputs']
    def checked(rel):
        p = ROOT/rel
        entry = next(e for e in sources if (ROOT/e['path'])==p)
        assert tiles.sha256(p)==entry['sha256']
        return p
    regs = {sea:read(checked(next(e['path'] for e in sources if sea.lower()+'_boundary_registration' in e['path']))) for sea in SEAS}
    west, east = regs.values()
    reg = east['registration']
    ox,oy = reg['translation_world_x'],reg['translation_world_y']
    for r in regs.values():
        assert all(reg[k]==r['registration'][k] for k in ('scale','world_size_px','translation_world_x','translation_world_y'))
    boxes = np.array([r['candidate_fill']['bbox_world_xyxy'] for r in regs.values()])
    x0,y0 = boxes[:,:2].min(axis=0).tolist()
    x1,y1 = (boxes[:,2:].max(axis=0)+1).tolist()
    crop = (x0-ox,y0-oy,x1-ox,y1-oy)
    with Image.open(checked(reg['world_source'])) as im:
        assert list(im.size)==reg['world_size_px']
        rgb = np.asarray(im.crop((x0,y0,x1,y1)).convert('RGB'),dtype=np.int16)
    # P1 v2 defines physical water on the unlettered base at the registered
    # world anchor. The oceans-and-seas registration image also carries ink.
    clean = ROOT/'Review/Cearoi reference images/Cëaroi New World Map flat no grid.png'
    assert tiles.sha256(clean)=='cd0286d81c693c93c4d906362a6a39b3e189a0f886defe4c765b2f69c6a93b08'
    with Image.open(clean) as im:
        assert list(im.size)==reg['world_size_px']
        bare = np.asarray(im.crop((x0,y0,x1,y1)).convert('RGB'),dtype=np.int16)
    q = (ANCHOR[1]-y0,ANCHOR[0]-x0)
    probe = dict(registered_rgb=rgb[q].tolist(),unlettered_rgb=bare[q].tolist())
    red,green,blue = bare.transpose(2,0,1)
    water = (blue>red+12)&(blue>green+4)
    with Image.open(checked(east['source_snapshot'])) as im:
        mark = np.asarray(im.crop(crop).convert('RGB'),dtype=np.int16)
    red,green,blue = mark.transpose(2,0,1)
    probe['marked_rgb'] = mark[q].tolist()
    masks = {}
    cuts = {}
    specs = (('Libera',west['components'],'LIBERA-RED-04',(red>180)&(green<100)&(blue<100)),
             ('Kunis',east['yellow_components'],'KUNIS-YELLOW-03',(red>180)&(green>180)&(blue<100)))
    bounds=[]
    for sea,components,cut_id,color in specs:
        item = next(u for u in components if u['id']==cut_id)
        a,b,c,d = item['bbox_world_xyxy']
        cut = np.zeros_like(water)
        sl = np.s_[b-y0:d-y0+1,a-x0:c-x0+1]
        cut[sl] = color[sl]
        probe[cut_id] = dict(stroke_pixels=int(cut.sum()),registered_pixels=item['pixels'],base_wet_crossings=int((cut&water).sum()))
        assert cut.any()
        cuts[sea] = cut
        bounds.append([a,b,c,d])
        with Image.open(checked(regs[sea]['candidate_fill']['mask_path'])) as im:
            masks[sea] = np.asarray(im.crop(crop).convert('L'))!=0
        assert int(masks[sea].sum())==regs[sea]['candidate_fill']['water_pixel_count']
    assert not (masks['Libera']&masks['Kunis']).any()
    # Limit unnamed transit to the registered throat between the two cuts.
    # All other oceans and all other entrance marks are outside the allowed route.
    a,b,c,d = bounds[0][0],min(v[1] for v in bounds),bounds[1][2],max(v[3] for v in bounds)
    corridor = np.zeros_like(water)
    corridor[b-y0:d-y0+1,a-x0:c-x0+1] = True
    corridor &= ~(masks['Libera']|masks['Kunis']|cuts['Libera']|cuts['Kunis'])
    ax,ay = ANCHOR
    contacts = inventoried(E/'sh21','check_r3/out/ROUTES.json')['results']
    cases = {}
    for sea in SEAS:
        roles = np.zeros(water.shape,np.uint8)
        half = corridor.copy()
        if sea=='Libera':
            half[:,ax-x0+1:] = False
        else:
            half[:,:ax-x0] = False
        roles[half] = 3
        roles[cuts[sea]] = 2
        roles[masks[sea]] = 1
        roles[~water] = 0
        tx,ty = contacts[sea]['witness']['terminal_world_xy']
        cases[sea] = (roles,(ty-y0,tx-x0))
    return cases,(ay-y0,ax-x0),(x0,y0),probe


def run(out):
    cases,anchor,origin,probe = build_inputs()
    results={}
    for sea,(roles,start) in cases.items():
        path = ordered_water_path(roles,start,anchor)
        results[sea] = dict(connected=path is not None,
            path_yx=path,steps=len(path)-1 if path else None,terminal_yx=start,
            terminal_role=int(roles[start]),anchor_role=int(roles[anchor]))
    save(out/'ROUTES.json',dict(origin_world_xy=origin,anchor_yx=anchor,results=results,
         source_pixel_evidence=probe,source_map_only=True,final_polygons=False))

if __name__=='__main__':
    run(output())
