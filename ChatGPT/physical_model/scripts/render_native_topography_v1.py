"""Native-pixel terrain review maps from verified v6 fields, tiled for memory."""
import argparse
import json
from pathlib import Path
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
from c1_registration_review_v1 import PROJECT, sha256, read_geometry
from audit_native_v1 import SHEETS, check_file

Image.MAX_IMAGE_PIXELS=None


def render(slug,output):
    start=time.perf_counter();rf=PROJECT/"v3_new_world/modeling/intermediates/rf1"
    path=rf/f"cont_elev_{slug}_rf1.npy";input_record=check_file(path)
    mask_path=rf/f"{slug}_rf1_masks.npz";mask_record=check_file(mask_path)
    h=np.load(path,mmap_mode="r");height,width=h.shape
    with np.load(mask_path) as z:land=z["land"];lakes=z["lakes"]
    reg=json.loads((rf.parent/"registration_all.json").read_text())[slug]
    geometry=read_geometry(PROJECT/"v3_new_world/CEAROI_V3_CONSTANTS.md")
    kmpx=abs(np.diff(reg["lat_deg"])[0])*np.pi*geometry["radius_km"]/180/height
    # V6 display palette from l3_b1_render.py; this alters appearance, never heights.
    levels=np.array([-3700,-300,0,300,900,1800,3000,4400,6000,8424.])
    colors=np.array([[70,45,40],[150,120,85],[120,150,95],[95,140,80],[135,160,85],
                     [170,165,100],[165,135,95],[155,140,130],[225,225,228],[252,252,255]])
    pad=80;header=240;footer=200
    canvas=Image.new("RGB",(width+2*pad,height+header+footer),"#f2efe9")
    az=np.deg2rad(315);alt=np.deg2rad(42)
    for y in range(0,height,128):
        end=min(height,y+128);lo=max(0,y-1);hi=min(height,end+1)
        a=np.array(h[lo:hi],dtype=np.float32)
        dy,dx=np.gradient(a,kmpx*1000)
        sl=slice(y-lo,end-lo);a=a[sl];dy=dy[sl]*2.6;dx=dx[sl]*2.6
        illumination=(-dx*np.sin(az)*np.cos(alt)+dy*np.cos(az)*np.cos(alt)+np.sin(alt))/np.sqrt(1+dx*dx+dy*dy)
        shade=.25+.95*np.clip(illumination,0,1)
        rgb=np.stack([np.interp(a,levels,colors[:,i]) for i in range(3)],axis=-1)
        rgb=np.clip(rgb*shade[:,:,None],0,255).astype(np.uint8)
        rgb[~land[y:end]]=(180,200,215);rgb[lakes[y:end]]=(60,120,195)
        canvas.paste(Image.fromarray(rgb),(pad,header+y))
    font_path=Path("C:/Windows/Fonts/arial.ttf")
    font=ImageFont.truetype(str(font_path),52) if font_path.exists() else ImageFont.load_default(size=52)
    small=ImageFont.truetype(str(font_path),31) if font_path.exists() else ImageFont.load_default(size=31)
    d=ImageDraw.Draw(canvas)
    d.text((pad,35),f"CEAROI / {slug.replace('_',' ').upper()} / NATIVE TOPOGRAPHIC REVIEW",font=font,fill="#263b35")
    d.text((pad,112),f"Approved Claude v6 elevation | {width} x {height} native data pixels | metres above sea level",font=small,fill="#263b35")
    d.text((pad,161),"Source-sheet orientation; registration under review. Freshwater blue; below-sea-level Riftlands remain dry land.",font=small,fill="#263b35")
    yy=header+height+38
    for i,(lo,hi) in enumerate(zip(levels[:-1],levels[1:])):
        xx=pad+i*(width//10)
        d.rectangle((xx,yy,xx+width//12,yy+35),fill=tuple(map(int,colors[i])))
        d.text((xx,yy+43),f"{lo:g} to {hi:g} m",font=small,fill="#263b35")
    d.text((pad,yy+100),"Hillshade is illustrative (2.6x vertical exaggeration). Ocean depth not yet built. Native numeric arrays remain the source of heights.",font=small,fill="#263b35")
    meta={"_meta":"render_native_topography_v1: existing approved RF1/v6 field rendered 1:1, no new terrain or adopted registration",
          "slug":slug,"elevation":input_record,"masks":mask_record,"pixel_data_shape":list(h.shape),
          "map_pixel_origin_xy":[pad,header],"orientation":"native source sheet, not geographic north",
          "nominal_km_per_source_pixel":float(kmpx),"vertical_exaggeration":2.6,"light_azimuth_deg":315,
          "light_altitude_deg":42,"numeric_data_reused":True,"producer_sha256":sha256(__file__)}
    png=PngImagePlugin.PngInfo();png.add_text("_meta",json.dumps(meta))
    dest=output/f"{slug}_native_topography_v6.png";canvas.save(dest,pnginfo=png,compress_level=3)
    canvas.thumbnail((1800,1800));canvas.save(output/f"{slug}_topography_preview.jpg",quality=94)
    meta["render_sha256"]=sha256(dest);meta["elapsed_seconds"]=time.perf_counter()-start
    (output/f"{slug}_native_topography_v6.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    print(f"{slug}: native {width}x{height}, saved {dest.stat().st_size/1e6:.1f} MB, {meta['elapsed_seconds']:.1f}s",flush=True)


def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);ap.add_argument("--slug",choices=list(SHEETS))
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    for slug in ([a.slug] if a.slug else SHEETS):render(slug,a.output)


if __name__=="__main__":main()
