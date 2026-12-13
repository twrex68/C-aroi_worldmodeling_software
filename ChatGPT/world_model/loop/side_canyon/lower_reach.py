"""Build the previous-mouth hollow and render the full-extent review pair."""
import hashlib
import json

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from feeder_check import HERE, relief
from build import WORLD
from world_model.terrain_side_canyon import narrow_lower_reach, trunk_rows

with np.load(HERE/"second-hollow.npz") as f:
    bank, center = f["height_m"], f["center_row_col"]
with np.load(HERE/"second-mouth.npz") as f:
    rock = f["parent_m"]
with np.load(HERE/"feeder-dem.npz") as f:
    phantom = f["coarse_m"]
y,x = np.indices(bank.shape)
major = np.interp(y,[103,114,122,130,136,143,149,155,162,169,177,185],
                    [95,93,92,89,87,83,77,77,71,70,73,72])
notch = (y>=122)&(y<=175)&(x>=52)&(x<=major+6)
opposite = y<=trunk_rows(center,0,bank.shape[1])
first_trial = narrow_lower_reach(bank, rock, center, notch)
trial = narrow_lower_reach(bank, rock, center, notch, turn_bank=True)
for mask in (notch,opposite):
    np.testing.assert_array_equal(trial[mask],bank[mask])
assert np.isfinite(trial).all() and np.all(trial>=bank)
assert np.array_equal(trial[[0,-1]],bank[[0,-1]]) and np.array_equal(trial[:,[0,-1]],bank[:,[0,-1]])
for name, digest in json.loads((HERE/"BASELINE.json").read_text())["files"].items():
    assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest
# Measure contiguous cross-row width around the same bed at fixed heights.
def widths(surface, level):
    result = []
    for row in range(110, 146):
        bed = 105 + np.argmin(bank[row,105:118])
        below = surface[row] <= bank[row,bed] + level
        assert below[bed]
        left = np.flatnonzero(~below[:bed])[-1]
        right = bed + np.flatnonzero(~below[bed:])[0]
        result.append(int(right-left-1)*50)
    return result


def trace(surface):
    y,x = 148,114
    path = [(y,x)]
    while y > trunk[x]+1:
        slope,dy,dx = max(((surface[y,x]-surface[y+j,x+i])/np.hypot(j,i),j,i)
                          for j in (-1,0,1) for i in (-1,0,1) if i or j)
        assert slope > 0, (y,x)
        y,x = y+dy,x+dx
        path.append((y,x))
    return path


trunk = trunk_rows(center,0,bank.shape[1])
report = {}
for label, surface in [("parent",bank),("first",first_trial),("trial",trial)]:
    report[label] = {"trace":trace(surface)}
    for height in (25,50,75):
        measures = widths(surface,height)
        report[label][str(height)] = measures
        print(label,height,np.median(measures),report[label]["trace"][-1])
(HERE/"reach-check.json").write_text(json.dumps(report,indent=2))
np.savez_compressed(HERE/"second-narrow.npz",height_m=first_trial,spacing_m=50,center_row_col=center)
np.savez_compressed(HERE/"second-reach.npz",height_m=trial,spacing_m=50,center_row_col=center)
font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",17)
for blind, filename in [(True,"reach-review.png"),(False,"reach-comparison.png")]:
    sheet = Image.new("RGB",(1376,744),"white")
    draw = ImageDraw.Draw(sheet)
    for row,(light,sign) in enumerate([("NW",1),("NE",-1)]):
        panels = [("Continuous hollow",bank),("First narrowing",first_trial),("Turning bank",trial)]
        if blind:
            panels = [("A",bank),("B",trial),("C",first_trial)]
        for col,(name,z) in enumerate(panels+[("Phantom Creek",phantom)]):
            # The 201-node model spans 10 km between edge nodes. Convert
            # to centers of the 200 intervening 50 m cells for the plate.
            if z.shape==(201,201):
                z = (z[:-1,:-1]+z[1:,:-1]+z[:-1,1:]+z[1:,1:])/4
            left,top=6+344*col,372*row
            draw.text((left,top+3),name+"  ·  "+light,font=font,fill="black")
            sheet.paste(relief(z,50,sign),(left,top+32))
    sheet.save(HERE/filename)
print("notch",notch.sum(),"opposite",opposite.sum(),"changed from previous mouth",np.count_nonzero(trial!=bank))

