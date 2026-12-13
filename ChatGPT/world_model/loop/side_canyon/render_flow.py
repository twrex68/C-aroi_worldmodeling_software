"""Prepare the blind full-extent plate and the dashboard comparison."""
import numpy as np
from PIL import Image
from build import HERE, render

def height(file, key="height_m"):
    with np.load(file) as f:
        return f[key]

prior = height(HERE/"second-mouth.npz")
candidate = height(HERE/"second-flow.npz")
grand = height(HERE.parent/"canyon_references/grand-50m.npz","z")
target = ("Grand Canyon",grand)
render([("A",candidate),("B",prior),target],HERE/"flow-review.png")
with Image.open(HERE/"flow-review.png") as im:
    im.crop((0,0,im.width,720)).save(HERE/"flow-full-scale.png")
render([("Previous mouth",prior),("Flow erosion trial",candidate),target],HERE/"flow-comparison.png",spur_detail=True)
with Image.open(HERE/"flow-comparison.png") as comp, Image.open(HERE/"park-process-reference.png") as parks:
    width = max(comp.width,parks.width)
    result = Image.new("RGB",(width,comp.height+parks.height),"white")
    result.paste(comp,((width-comp.width)//2,0))
    result.paste(parks,((width-parks.width)//2,comp.height))
    result.save(HERE/"second.png")
with Image.open(HERE/"flow-full-scale.png") as im:
    im.save(HERE/"second-review.png")

