"""Render the mapped Phantom–Bright Angel junction from a single USGS DEM."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
REF = HERE.parent / "canyon_references"
sys.path.insert(0, str(REF))
from sources import frame


def relief(z, pitch, east_sign):
    south, east = np.gradient(z, pitch)
    intensity = (.5 * south + east_sign * .5 * east + np.sqrt(.5)) / np.sqrt(1 + south**2 + east**2)
    return Image.fromarray(np.uint8(255 * np.clip(intensity, 0, 1))).resize(
        (330,330), Image.Resampling.LANCZOS)


def main():
    reaches = json.loads((REF/"grand-streams.json").read_bytes())["features"]
    feeder = next(f for f in reaches if f["attributes"]["permanent_identifier"] == "126015322")
    junction = feeder["geometry"]["paths"][0][-1]
    assert sum(f["attributes"]["gnis_name"] == "Bright Angel Creek" and
               junction in f["geometry"]["paths"][0] for f in reaches) == 2
    lon, lat = junction
    sx, sy = frame(lon, lat)
    source = json.loads((REF/"grand-measurements.json").read_bytes())["sources"][0]
    tile = REF / source["tile"]
    with tile.open("rb") as src:
        digest = hashlib.sha256()
        for block in iter(lambda: src.read(1048576), b""):
            digest.update(block)
    assert digest.hexdigest() == json.loads((REF/"NATIVE-HASHES.json").read_bytes())[0]["sha256"]
    Image.MAX_IMAGE_PIXELS = 125000000
    with Image.open(tile) as im:
        dx, dy, _ = im.tag_v2[33550]
        *_, west, north, _ = im.tag_v2[33922]
        offsets = (np.arange(1000) + .5)*10 - 5000
        col = (lon + offsets/sx - west)/dx - .5
        row = (north - lat + offsets/sy)/dy - .5
        left, top = int(col.min())-1, int(row.min())-1
        box = left,top,int(col.max())+3,int(row.max())+3
        assert left>=0 and top>=0 and box[2]<=im.width and box[3]<=im.height
        patch = np.array(im.crop(box), dtype=float)
        assert np.isfinite(patch).all() and not (patch == float(im.tag_v2[42113])).any()
        fine = map_coordinates(patch,np.meshgrid(row-top,col-left,indexing="ij"),order=1)
    coarse = fine.reshape(200,5,200,5).mean(axis=(1,3))
    assert abs(fine.mean()-coarse.mean()) < 1e-9
    np.savez_compressed(HERE/"feeder-dem.npz",fine_m=fine,coarse_m=coarse,center_lon_lat=junction)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",17)
    plate = Image.new("RGB",(690,752),"white")
    draw = ImageDraw.Draw(plate)
    for idx,(tag,sign) in enumerate([("Northwest",1),("Northeast",-1)]):
        images = [relief(fine,10,sign),relief(coarse,50,sign)]
        blind = Image.new("RGB",(690,364),"white")
        labels = ImageDraw.Draw(blind)
        for col,(img,title) in enumerate(zip(images,["10 m","50 m"])):
            x = 8+344*col
            y = 376*idx
            draw.text((x,y+3),f"{title}  ·  {tag}",font=font,fill="black")
            plate.paste(img,(x,y+34))
            blind_x = 8+344*(1-col if idx else col)
            labels.text((blind_x,3),"A" if blind_x==8 else "B",font=font,fill="black")
            blind.paste(img,(blind_x,30))
        blind.save(HERE/f"feeder-{tag.lower()}.png")
    plate.save(HERE/"feeder.png")
    print("junction",junction,"source",tile.name,"native meters",dx*sx,dy*sy,
          "fine range",fine.min(),fine.max(),"coarse range",coarse.min(),coarse.max())

if __name__ == "__main__":
    main()

