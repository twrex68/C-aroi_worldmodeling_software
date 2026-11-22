"""Allow a face-connected approach to the original cut across confirmed base water."""
from scipy import ndimage
from unlettered import build_inputs, ROOT, Image, np, ordered_water_path, output, save


def interfaces():
    cases,anchor,origin,probe = build_inputs()
    x0,y0 = origin
    h,w = cases['Libera'][0].shape
    with Image.open(ROOT/'Review/Cearoi reference images/Cëaroi New World Map flat no grid.png') as im:
        rgb = np.asarray(im.crop((x0,y0,x0+w,y0+h)).convert('RGB'),dtype=np.int16)
    r,g,b = rgb.transpose(2,0,1)
    water = (b>r+12)&(b>g+4)
    any_named = (cases['Libera'][0]==1)|(cases['Kunis'][0]==1)
    for sea,(roles,start) in cases.items():
        cut = roles==2
        approach = water & ~any_named & ~cut & ndimage.binary_dilation(cut) & ndimage.binary_dilation(roles==1)
        transit = roles.copy()
        transit[approach] = 1
        yield sea,transit,start,anchor,origin,cut,approach


def run(out):
    results = {}
    for sea,roles,start,anchor,origin,cut,approach in interfaces():
        path = ordered_water_path(roles,start,anchor)
        assert path is not None
        trace = tuple(np.array(path).T)
        assert cut[trace].any()
        results[sea] = dict(path_yx=path,steps=len(path)-1,approach_crossed=int(approach[trace].sum()),
            approach_world_xy=[[int(x+origin[0]),int(y+origin[1])] for y,x in path if approach[y,x]],
            original_cut_pixels=int(cut[trace].sum()))
    save(out/'WITNESSES.json',dict(results=results,anchor_yx=anchor,origin_world_xy=origin,final_polygons=False))

if __name__=='__main__':
    run(output())
