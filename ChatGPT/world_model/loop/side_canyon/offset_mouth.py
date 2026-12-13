"""Build the pre-grade bank trial and render the full-extent review pair."""
import hashlib
import json

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from feeder_check import HERE, relief
from build import WORLD
from world_model.terrain_side_canyon import carve_offset_noses, trunk_rows

with np.load(HERE/"second-taper.npz") as f:
    raw, bank, center = f["parent_m"], f["height_m"], f["center_row_col"]
with np.load(WORLD/"evidence/c01111/candidate_r1/out/LATEST-COMPLETE-50m.npz") as f:
    cy,cx = center
    np.testing.assert_array_equal(raw,(f["bedrock_m"]+f["cover_m"])[cy-100:cy+101,cx-100:cx+101][::-1])
with np.load(HERE/"second-flow.npz") as f:
    previous = f["height_m"]
with np.load(HERE/"feeder-dem.npz") as f:
    phantom = f["coarse_m"]
y,x = np.indices(bank.shape)
major = np.interp(y,[103,114,122,130,136,143,149,155,162,169,177,185],
                    [95,93,92,89,87,83,77,77,71,70,73,72])
notch = (y>=122)&(y<=175)&(x>=52)&(x<=major+6)
opposite = y<=trunk_rows(center,0,bank.shape[1])
trial = carve_offset_noses(raw, bank, center, 0, notch)
for mask in (notch,opposite):
    np.testing.assert_array_equal(trial[mask],previous[mask])
assert np.isfinite(trial).all() and np.all(trial<=raw+1e-8)
assert np.array_equal(trial[[0,-1]],bank[[0,-1]]) and np.array_equal(trial[:,[0,-1]],bank[:,[0,-1]])
for name, digest in json.loads((HERE/"BASELINE.json").read_text())["files"].items():
    assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest
np.savez_compressed(HERE/"second-offset.npz",height_m=trial,spacing_m=50,center_row_col=center)
font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",17)
for blind, filename in [(True,"offset-review.png"),(False,"offset-comparison.png")]:
    sheet = Image.new("RGB",(1032,744),"white")
    draw = ImageDraw.Draw(sheet)
    for row,(light,sign) in enumerate([("NW",1),("NE",-1)]):
        panels = [("Previous erosion trial",previous),("Offset spur noses",trial)]
        if blind:
            panels = [("A",trial),("B",previous)]
        for col,(name,z) in enumerate(panels+[("Phantom Creek",phantom)]):
            # The 201-node model spans 10 km between edge nodes. Convert
            # to centers of the 200 intervening 50 m cells for the plate.
            if z.shape==(201,201):
                z = (z[:-1,:-1]+z[1:,:-1]+z[:-1,1:]+z[1:,1:])/4
            left,top=6+344*col,372*row
            draw.text((left,top+3),name+"  ·  "+light,font=font,fill="black")
            sheet.paste(relief(z,50,sign),(left,top+32))
    sheet.save(HERE/filename)
print("notch",notch.sum(),"opposite",opposite.sum(),"changed from pre-mouth bank",np.count_nonzero(trial!=bank))

