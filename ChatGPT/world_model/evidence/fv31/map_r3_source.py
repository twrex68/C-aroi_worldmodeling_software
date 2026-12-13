"""Render the actual v3 and v4 F3 terrain on one common grid, colour scale and transect."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import traceback

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import rasterio
from rasterio.enums import ColorInterp
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'fv30'
sys.path.insert(0, str(PREVIOUS))
palette_spec = importlib.util.spec_from_file_location('fjord_v3_palette', PREVIOUS / 'map.py')
palette = importlib.util.module_from_spec(palette_spec)
palette_spec.loader.exec_module(palette)
NODATA = -9999.


def latest(folder, job, filename):
    records = folder.glob(f'{job}_r*/out/{filename}')
    return max(records, key=lambda path: int(path.parents[1].name.rsplit('_r', 1)[1]))


def candidate_path(record, receipt, store):
    value = Path(record['candidate_path'])
    if value.is_absolute():
        return value
    for origin in (store, receipt.parent, HERE):
        if (origin/value).is_file():
            return origin/value
    raise FileNotFoundError(value)


def verified_copy(source, destination):
    if not destination.exists():
        with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
            temp = Path(folder)/destination.name
            shutil.copyfile(source, temp)
            assert file_identity(source) == file_identity(temp)
            os.replace(temp, destination)
    assert file_identity(source) == file_identity(destination)


def write_relief(path, image, profile):
    pixels = np.asarray(image).transpose(2,0,1)
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            temp = Path(folder)/path.name
            with rasterio.open(temp, 'w', **profile) as ds:
                ds.write(pixels)
                ds.colorinterp = (ColorInterp.red, ColorInterp.green, ColorInterp.blue)
            os.replace(temp,path)
    with rasterio.open(path) as ds:
        assert ds.transform == profile['transform'] and ds.crs == profile['crs']
        assert np.array_equal(ds.read(),pixels)


def read_section(data, affine, section, offsets):
    positions = np.array(section['xy']) + offsets[:,None]*np.array(section['cross_axis'])
    row = np.floor((positions[:,1]-affine.f)/affine.e).astype(int)
    col = np.floor((positions[:,0]-affine.c)/affine.a).astype(int)
    inside = (row>=0) & (row<data.shape[1]) & (col>=0) & (col<data.shape[2])
    result = np.full(len(positions), np.nan)
    wet = data[1,row[inside],col[inside]] != NODATA
    wet_indices = np.flatnonzero(inside)[wet]
    result[wet_indices] = data[0,row[wet_indices],col[wet_indices]]
    return result


def section_bounds(profiles, offsets):
    middle = int(np.argmin(abs(offsets)))
    banks = []
    for bed in profiles:
        assert np.isfinite(bed[middle])
        dry = ~np.isfinite(bed)
        left = np.flatnonzero(dry[:middle])
        right = np.flatnonzero(dry[middle+1:])
        banks.append((int(left[-1]) if left.size else 0,
                      int(middle+1+right[0]) if right.size else len(bed)-1))
    return max(0,min(x[0] for x in banks)-5), min(len(offsets)-1,max(x[1] for x in banks)+5)


def plot_comparison(images, profiles, offsets, affine, control, destination):
    paper = (247,246,239)
    ink = (36,51,53)
    muted = (81,95,94)
    rule = (185,192,177)
    w,h = images[0].size
    margin,gap,top = 36,24,148
    width = margin*2+gap+2*w
    bottom = top+h
    height = bottom+253
    x_origins = [margin, margin+w+gap]
    plate = Image.new('RGB',(width,height),paper)
    draw = ImageDraw.Draw(plate)
    fontdir = Path('C:/Windows/Fonts')
    def font(n,bold=False,serif=False):
        ff = ('georgiab.ttf' if bold else 'georgia.ttf') if serif else ('segoeuib.ttf' if bold else 'segoeui.ttf')
        return ImageFont.truetype(str(fontdir/ff),n)
    def text(x,y,s,n=15,bold=False,color=ink,serif=False,anchor=None):
        draw.text((x,y),s,font=font(n,bold,serif),fill=color,anchor=anchor)
    text(margin,19,'CËAROI   /   NORTHERN LP   /   PLATE F3',14,True,muted)
    text(margin,40,'The orange arm at the main fjord',32,serif=True)
    text(margin,87,'Trunk 531  ·  Branch o1605  ·  74.3993° N, 73.1864° E  ·  50 m cells  ·  Grid north up',15,color=muted)
    lo,hi = section_bounds(profiles,offsets)
    center = np.array(control['selected_section']['xy'])
    cross = np.array(control['selected_section']['cross_axis'])
    floor = 50*int(np.floor(np.nanmin([np.nanmin(bed[lo:hi+1]) for bed in profiles])/50))
    floor = min(-100,floor)
    for index,(x,img,bed) in enumerate(zip(x_origins,images,profiles)):
        text(x,116,('Previous terrain  ·  v3','Revised terrain  ·  v4')[index],20,True)
        plate.paste(img,(x,top))
        draw.rectangle((x-1,top-1,x+w,top+h),outline=rule)
        def pixel(xy):
            return (x+(xy[0]-affine.c)/affine.a,top+(xy[1]-affine.f)/affine.e)
        fx,fy = pixel(control['source_fork_xy'])
        draw.ellipse((fx-5,fy-5,fx+5,fy+5),outline=(255,249,222),width=2)
        for station,length in ((offsets[lo],150.),(offsets[hi],-150.)):
            begin = pixel(center+station*cross)
            end = pixel(center+(station+length)*cross)
            draw.line((begin,end),fill=(249,247,224),width=5)
            draw.line((begin,end),fill=(56,57,45),width=2)
        bar_x,bar_y = x+15,bottom-17
        draw.line((bar_x,bar_y,bar_x+100,bar_y),fill=(250,249,232),width=6)
        draw.line((bar_x,bar_y,bar_x+100,bar_y),fill=ink,width=2)
        for k in (bar_x,bar_x+100):
            draw.line((k,bar_y-4,k,bar_y+2),fill=ink,width=2)
        draw.text((bar_x,bar_y-21),'5 km',font=font(12,True),fill=ink,stroke_width=2,stroke_fill=paper)
        text(x,bottom+34,'Bed across the orange arm',15,True)
        gx,gy,gw,gh = x+44,bottom+64,w-62,59
        for level in range(0,floor-1,-50):
            py = gy+(level/floor)*gh
            draw.line((gx,py,gx+gw,py),fill=(211,217,204))
            text(gx-6,py,str(level),11,color=muted,anchor='rm')
        text(x,bottom+58,'m',12,color=muted)
        points=[]
        for i in range(lo,hi+1):
            if np.isfinite(bed[i]):
                points.append((gx+gw*(i-lo)/(hi-lo),gy+gh*bed[i]/floor))
            if not np.isfinite(bed[i]) or i==hi:
                if len(points)>1:
                    draw.line(points,fill=(31,101,125),width=2)
                points=[]
        text(gx,bottom+130,f'{offsets[lo]/1000:+.1f} km',12,color=muted)
        text(gx+gw,bottom+130,f'{offsets[hi]/1000:+.1f} km',12,color=muted,anchor='ra')
    text(margin,bottom+8,'The ring marks the drawn fork. The ticks mark the ends of the bed profile.',14,color=muted)
    draw.line((margin,bottom+160,width-margin,bottom+160),fill=rule)
    legend = [(margin,(148,155,127),'Computed land relief'),(margin+214,(48,125,147),'Computed seabed'),
              (margin+420,(225,224,204),'Mapped land, elevation unavailable'),
              (margin+757,(196,211,210),'Mapped water, depth unavailable')]
    for x,swatch,label in legend:
        draw.rectangle((x,bottom+177,x+13,bottom+190),fill=swatch,outline=rule)
        text(x+20,bottom+174,label,13,color=muted)
    text(margin,bottom+208,'Which shore bends or tributary junctions still look artificial?',18,True)
    plate.save(destination)
    with Image.open(destination) as check:
        assert check.size == (width,height)
    return width,height,(lo,hi)


def main(out):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store = Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    prev = load_json(PREVIOUS/'build_r3/out/BUILD.json')
    prev_check = load_json(PREVIOUS/'check_r4/out/CHECK.json')
    manifest = load_json(store/prev['release'])
    base = store/prev['paths'][1]
    restart = store/prev['paths'][2]
    assert file_identity(base)==manifest['files'][prev['paths'][1]]
    assert file_identity(restart)==manifest['files'][prev['paths'][2]]
    receipt = latest(HERE,'build','BUILD.json')
    build = load_json(receipt)
    candidate = candidate_path(build,receipt,store)
    candidate_id = file_identity(candidate)
    assert candidate_id == build['candidate_identity']
    out.mkdir(parents=True,exist_ok=True)
    review = data/'LP-review-data/ArcGIS'/('LP-F3-junction-review-v4-'+candidate_id['sha256'][:10])
    review.mkdir(parents=True,exist_ok=True)
    with np.load(restart) as src:
        marine,fresh = src['native_marine'],src['fresh']
    offsets = np.asarray(prev_check['projected_offsets_m'])
    images, profiles = [], []
    paths = {}
    for index,path in enumerate((base,candidate)):
        with rasterio.open(path) as ds:
            assert (ds.height,ds.width,ds.count)==(440,520,2) and ds.nodata==NODATA
            assert ds.transform.a==50 and ds.transform.e==-50 and ds.transform.b==ds.transform.d==0
            if index==0:
                affine, crs = ds.transform,ds.crs
            else:
                assert ds.transform==affine and ds.crs==crs
            values = ds.read()
            profiles.append(read_section(values,affine,prev_check['selected_section'],offsets))
            image = palette.paint(values,marine,fresh)
            images.append(image)
            profile = dict(driver='GTiff',width=ds.width,height=ds.height,count=3,dtype='uint8',
                           photometric='RGB',compress='deflate',tiled=True,crs=crs,transform=affine)
        label = ('Previous fork (v3)','Refined fork (v4)')[index]
        relief = review/(label+' relief.tif')
        write_relief(relief,image,profile)
        paths[label]=str(relief)
    old_profile = np.array([np.nan if x is None else x for x in prev_check['selected_section']['profiles'][1]['wet_bed_m']])
    assert np.array_equal(old_profile,profiles[0],equal_nan=True)
    baseline_rgb = load_json(HERE.parent/'wc30/view_r2/out/SOURCES.json')['layers']['Revised fork']
    with rasterio.open(baseline_rgb) as ds:
        assert np.array_equal(ds.read().transpose(1,2,0),np.asarray(images[0]))
    name='F3-fork-v3-v4-comparison.png'
    width,height,(lo,hi)=plot_comparison(images,profiles,offsets,affine,prev_check,out/name)
    verified_copy(out/name, review/name)
    numeric = review/'Refined fork elevation and stage.tif'
    verified_copy(candidate,numeric)
    paths['Fork elevation and stage']=str(numeric)
    valid = values[0][values[0]!=NODATA].astype(float)
    stats = dict(min=float(valid.min()),max=float(valid.max()),mean=float(valid.mean()),
                 stddev=float(valid.std()),nsamples=len(valid))
    record=dict(status='PASS',image=name,review_image=str(review/name),width=width,height=height,
                map_panes_px=list(images[0].size),map_extent_m=[26000,22000],source_pixels_per_display_pixel=1,
                review_only=True,previous_terrain=str(base),previous_identity=file_identity(base),
                candidate_path=str(candidate),candidate_identity=candidate_id,build_receipt=str(receipt),
                previous_relief_pixel_exact=True,source_fork_xy=prev_check['source_fork_xy'],
                transect_xy=prev_check['selected_section']['xy'],projected_offsets_m=offsets[lo:hi+1].tolist(),
                profiles_m=[[float(z) if np.isfinite(z) else None for z in bed[lo:hi+1]] for bed in profiles],
                layers=paths,statistics=stats,folder=str(review),sha256=file_identity(out/name)['sha256'])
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
