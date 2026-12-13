"""Show the final v4 fork beside the v5 candidate at matching scale and light."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import traceback

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import rasterio
from scipy import ndimage

from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
PREV = HERE.parent / 'fv31'
DETAIL = (4, 292, 134, 357)  # left, top, right, bottom; source cells on the southwest wall.
ZOOM = 4
PREVIOUS = 'Previous fork (v4)'
CANDIDATE = 'Refined fork (v5)'
PLAIN = ('Previous shaded relief (v4)', 'Refined shaded relief (v5)')
CONTOURED = ('Previous contours and relief (v4)', 'Refined contours and relief (v5)')


def previous_renderer():
    spec = importlib.util.spec_from_file_location('fjord_v4_renderer', PREV/'map.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def wall_detail(values, renderer):
    """Omit contour ink, preserving the published dry palette and physical light exactly."""
    left, top, right, bottom = DETAIL
    # Read one neighbour in each direction so the central difference at every
    # displayed cell matches the normal used to paint the whole relief.
    elevation, stage = values[:, top-1:bottom+1, left-1:right+1]
    assert np.all(elevation != -9999) and np.all(stage == -9999)
    dy, dx = np.gradient(elevation, 50., 50.)
    light = (.42*dx + .57*dy + .70) / np.sqrt(1 + dx*dx + dy*dy)
    brightness = np.clip(1 + .64*(light-.70), .58, 1.27)
    stops = [0, 80, 200, 330, 500, 675, 900]
    rgb = [[190,188,154], [169,170,138], [146,153,125], [143,143,124],
           [160,154,138], [187,179,160], [218,211,191]]
    raw = renderer.palette.colors(elevation, stops, rgb) * brightness[:,:,None]
    raw = np.uint8(np.clip(raw[1:-1,1:-1], 0, 255))
    return Image.fromarray(raw)


def physical_relief(values, renderer, contoured):
    """Use native elevations, the v4 physical normal and palette, with contour ink omitted."""
    elevation, stage = values
    wet = stage != -9999
    output = np.empty((*elevation.shape,3), dtype=np.uint8)
    land_colors = [[190,188,154], [169,170,138], [146,153,125], [143,143,124],
                   [160,154,138], [187,179,160], [218,211,191]]
    water_colors = [[177,215,202], [133,196,191], [89,164,174], [58,133,153],
                    [39,106,132], [28,83,114], [21,65,94]]
    tested = 0
    for mask, is_water, stops, colors, interval in (
        (wet,True,[0,10,30,55,80,105,130],water_colors,25.),
        (~wet,False,[0,80,200,330,500,675,900],land_colors,100.),
    ):
        if not mask.any():
            continue
        fill = elevation[tuple(ndimage.distance_transform_edt(
            ~mask,return_distances=False,return_indices=True))]
        dy,dx = np.gradient(fill,50.,50.)
        nz = 1/np.sqrt(1+dx*dx+dy*dy)
        light = (.42*dx + .57*dy + .70)*nz
        brightness = np.clip(1 + .64*(light-.70),.58,1.27)
        heights = -elevation[mask] if is_water else elevation[mask]
        rgb = renderer.palette.colors(heights,stops,colors) * brightness[mask,None]
        output[mask] = np.uint8(np.clip(rgb,0,255))
        # Validate every cell to which the inherited painter applied no cartographic ink.
        bands = np.floor(fill/interval).astype(int)
        drawn = ((np.roll(bands,1,axis=0)!=bands)&np.roll(mask,1,axis=0)) | (
                    (np.roll(bands,1,axis=1)!=bands)&np.roll(mask,1,axis=1))
        normal = mask & ~drawn
        assert np.array_equal(output[normal],np.asarray(contoured)[normal])
        tested += int(normal.sum())
    return Image.fromarray(output), tested


def plate(images, details, transform, fork, destination):
    paper, ink, muted = (247,246,239), (36,51,53), (81,95,94)
    rule, pale = (185,192,177), (255,249,222)
    width, height = images[0].size
    inset_w, inset_h = [v*ZOOM for v in details[0].size]
    assert inset_w == width
    margin, gutter, top = 36, 24, 143
    bottom = top + height
    detail_top = bottom + 65
    foot = detail_top + inset_h + 14
    panel = Image.new('RGB', (2*(margin+width)+gutter, foot+99), paper)
    draw = ImageDraw.Draw(panel)
    fonts = Path('C:/Windows/Fonts')
    def face(n, bold=False, serif=False):
        name = 'georgia.ttf' if serif else 'segoeuib.ttf' if bold else 'segoeui.ttf'
        return ImageFont.truetype(str(fonts/name), n)
    def text(x,y,label,n=14,bold=False,color=ink,serif=False):
        draw.text((x,y),label,font=face(n,bold,serif),fill=color)
    def scale(x,y,length,label):
        draw.line((x,y,x+length,y),fill=pale,width=6)
        draw.line((x,y,x+length,y),fill=ink,width=2)
        for px in (x,x+length):
            draw.line((px,y-4,px,y+3),fill=ink,width=2)
        draw.text((x,y-22),label,font=face(13,True),fill=ink,stroke_width=2,stroke_fill=paper)

    text(margin,17,'CËAROI   /   NORTHERN LP   /   PLATE F3',14,True,muted)
    text(margin,39,'Relief around the orange arm',33,serif=True)
    text(margin,85,'Trunk 531  ·  Branch o1605  ·  74.3993° N, 73.1864° E  ·  50 m cells  ·  Grid north up',15,color=muted)
    cell_x = (fork[0]-transform.c)/transform.a
    cell_y = (fork[1]-transform.f)/transform.e
    left,up,right,down = DETAIL
    for i,(image,detail) in enumerate(zip(images,details,strict=True)):
        x = margin + i*(width+gutter)
        text(x,113,('Previous terrain  ·  v4','Revised terrain  ·  v5')[i],20,True)
        panel.paste(image,(x,top))
        draw.rectangle((x-1,top-1,x+width,top+height),outline=rule)
        cx,cy = x+cell_x,top+cell_y
        draw.ellipse((cx-5,cy-5,cx+5,cy+5),outline=pale,width=2)
        for edge,step_x in ((left,1),(right-1,-1)):
            for row,step_y in ((up,1),(down-1,-1)):
                p = (x+edge,top+row)
                stroke = [(p[0]+step_x*9,p[1]),p,(p[0],p[1]+step_y*9)]
                draw.line(stroke,fill=ink,width=3)
                draw.line(stroke,fill=pale,width=1)
        scale(x+15,bottom-17,100,'5 km')
        enlarged = detail.resize((inset_w,inset_h),Image.Resampling.NEAREST)
        panel.paste(enlarged,(x,detail_top))
        draw.rectangle((x-1,detail_top-1,x+width,detail_top+inset_h),outline=rule)
        scale(x+15,detail_top+inset_h-17,80,'1 km')
    text(margin,bottom+10,'Southwest wall',18,True)
    text(margin,bottom+35,'Bracketed area enlarged 4×. The close views show the same lighting with contour lines turned off.',14,color=muted)
    draw.line((margin,foot,panel.width-margin,foot),fill=rule)
    for x,col,label in ((margin,(148,155,127),'Land relief'),(margin+144,(48,125,147),'Seabed')):
        draw.rectangle((x,foot+15,x+13,foot+28),fill=col,outline=rule)
        text(x+20,foot+12,label,13,color=muted)
    text(margin+266,foot+12,'Ring marks the drawn fork. Overview contours are 100 m on land and 25 m underwater.',13,color=muted)
    text(margin,foot+51,'Where do carving marks still interrupt the natural relief?',18,True)
    panel.save(destination)
    with Image.open(destination) as saved:
        assert saved.size == panel.size
    return panel.size


def main(out):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    renderer = previous_renderer()
    pub = load_json(PREV/'export_r2/out/PUBLISHED.json')
    previous = load_json(PREV/'map_r7/out/MAP.json')
    store = Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    release = store/pub['manifest']
    assert file_identity(release)['sha256'] == pub['sha256']
    base = Path(pub['terrain'])
    base_id = file_identity(base)
    assert base_id == load_json(release)['files'][base.relative_to(store).as_posix()] == previous['candidate_identity']
    build_file = renderer.latest(HERE,'build','BUILD.json')
    build = load_json(build_file)
    candidate = Path(build['candidate'])
    candidate_id = file_identity(candidate)
    assert candidate.is_absolute() and candidate_id == build['candidate_identity']
    target = data/'LP-review-data/ArcGIS'/('LP-F3-junction-review-v5-'+candidate_id['sha256'][:10])
    target.mkdir(parents=True,exist_ok=True)
    out.mkdir(parents=True,exist_ok=True)
    images, details, layers, plain_counts = [], [], {}, []
    for label,path in ((PREVIOUS,base),(CANDIDATE,candidate)):
        with rasterio.open(path) as ds:
            assert (ds.count,ds.height,ds.width)==(2,440,520) and ds.nodata==-9999
            assert ds.transform.a==50 and ds.transform.e==-50 and ds.transform.b==ds.transform.d==0
            if label==PREVIOUS:
                crs, transform = ds.crs, ds.transform
            else:
                assert ds.crs==crs and ds.transform==transform
            values = ds.read()
            assert np.isfinite(values).all() and np.all(values[0] != ds.nodata)
            # Complete height and stage coverage means no fallback land/water colors can appear.
            blank = np.zeros(values.shape[1:],bool)
            overview = renderer.palette.paint(values,blank,blank)
            detail = wall_detail(values,renderer)
            plain, tested = physical_relief(values,renderer,overview)
            np.testing.assert_allclose(np.asarray(detail),np.asarray(plain.crop(DETAIL)),
                                       rtol=0,atol=1)
            images.append(overview)
            details.append(detail)
            profile = dict(driver='GTiff',width=ds.width,height=ds.height,count=3,dtype='uint8',
                           photometric='RGB',compress='deflate',tiled=True,crs=crs,transform=transform)
        index = (PREVIOUS,CANDIDATE).index(label)
        for display, pixels in ((PLAIN[index],plain),(CONTOURED[index],overview)):
            relief = target/(display+'.tif')
            renderer.write_relief(relief,pixels,profile)
            layers[display] = str(relief)
        plain_counts.append(tested)
    with rasterio.open(previous['layers']['Refined fork (v4)']) as source:
        assert source.crs==crs and source.transform==transform
        assert np.array_equal(source.read().transpose(1,2,0),np.asarray(images[0]))
    left,top,right,bottom = DETAIL
    for overview,detail in zip(images,details,strict=True):
        # Where the earlier renderer drew no contour, both forms reproduce core
        # painting at the same exposure. A one-DN tolerance covers float order.
        whole=np.asarray(overview)[top:bottom,left:right].astype('int16')
        detail_pixels=np.asarray(detail).astype('int16')
        diff = detail_pixels-whole
        assert diff.min()>=-1
        assert np.mean(np.max(abs(diff),axis=2)<=1)>.5
    name='F3-fork-v4-v5-comparison.png'
    size = plate(images,details,transform,previous['source_fork_xy'],out/name)
    renderer.verified_copy(out/name,target/name)
    native_name='F3-fork-v5-shaded-relief.png'
    plain.save(out/native_name)
    with Image.open(out/native_name) as native:
        assert np.array_equal(np.asarray(native),np.asarray(plain))
    renderer.verified_copy(out/native_name,target/native_name)
    numeric = target/'Refined fork elevation and stage.tif'
    renderer.verified_copy(candidate,numeric)
    layers['Fork elevation and stage'] = str(numeric)
    valid = values[0].astype(float)
    stats = dict(min=float(valid.min()),max=float(valid.max()),mean=float(valid.mean()),
                 stddev=float(valid.std()),nsamples=int(valid.size))
    record = dict(status='PASS',review_only=True,image=name,review_image=str(target/name),
                  width=size[0],height=size[1],map_panes_px=list(images[0].size),map_extent_m=[26000,22000],
                  source_pixels_per_display_pixel=1,detail_source_box=list(DETAIL),
                  detail_enlargement=ZOOM,detail_relighted=False,detail_contours_drawn=False,
                  previous_terrain=str(base),previous_identity=base_id,previous_relief_pixel_exact=True,
                  candidate_path=str(candidate),candidate_identity=candidate_id,build_receipt=str(build_file),
                  native_relief_png=str(target/native_name),native_relief_identity=file_identity(target/native_name),
                  exact_noncontour_pixels_v4_v5=plain_counts,physical_relief_size=list(plain.size),
                  source_fork_xy=previous['source_fork_xy'],layers=layers,statistics=stats,folder=str(target),
                  sha256=file_identity(out/name)['sha256'])
    (out/'MAP.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',required=True,type=Path)
    args,_=parser.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        main(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
