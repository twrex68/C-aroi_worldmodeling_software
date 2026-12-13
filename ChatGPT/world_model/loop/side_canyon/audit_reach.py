"""Read saved surfaces and the review receipt. No terrain construction."""
from pathlib import Path
import hashlib
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import minimum_filter

HERE = Path(__file__).resolve().parent


def terminals(z):
    # Resolve receivers in ascending elevation order. Ties match lower_reach.trace.
    dest = np.arange(z.size).reshape(z.shape)
    for index in np.argsort(z.ravel()):
        y, x = divmod(int(index), z.shape[1])
        if y in (0, z.shape[0]-1) or x in (0, z.shape[1]-1):
            continue
        slope, dy, dx = max(((z[y,x]-z[y+j,x+i])/np.hypot(j,i),j,i)
                            for j in (-1,0,1) for i in (-1,0,1) if i or j)
        if slope > 0:
            dest[y,x] = dest[y+dy,x+dx]
    neighbors = np.ones((3,3),bool)
    neighbors[1,1] = False
    return dest, z < minimum_filter(z,footprint=neighbors,mode="nearest")


def main():
    receipt = json.loads((HERE/"reach-check.json").read_bytes())
    results = {}
    parent = None
    canvas = Image.new("RGB",(1260,535),"white")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",18)
    for i,(name,title,key) in enumerate([("hollow","Previous hollow","parent"),
                                         ("narrow","First narrowing","first"),
                                         ("reach","Turning bank","trial")]):
        source = HERE/f"second-{name}.npz"
        with np.load(source) as f:
            z = f["height_m"]
        dest,pits = terminals(z)
        if parent is None:
            parent, old_dest, old_pits = z, dest, pits
        # Independently check the saved width counts against contiguous runs.
        for height in (25, 50, 75):
            for y in range(110,146):
                x = 105 + np.argmin(parent[y,105:118])
                valid = z[y] <= parent[y,x] + height
                left = right = x
                while left > 0 and valid[left-1]:
                    left -= 1
                while right+1 < z.shape[1] and valid[right+1]:
                    right += 1
                assert valid[x] and 50*(right-left+1) == receipt[key][str(height)][y-110]
        for start, end in zip(receipt[key]["trace"],receipt[key]["trace"][1:]):
            assert z[tuple(start)] > z[tuple(end)]
            assert max(abs(a-b) for a,b in zip(start,end)) == 1
        new = pits & ~old_pits
        changed = (old_dest == 135*z.shape[1]) & new.ravel()[dest]
        results[name] = dict(sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            strict_minima=int(pits.sum()),new_pits=np.argwhere(new).tolist(),
            west_to_new_pit=int(changed.sum()), max_raise_m=float((z-parent).max()),
            changed_cells=int(np.count_nonzero(z!=parent)),
            median_width_m=[float(np.median(receipt[key][str(level)])) for level in (25,50,75)])
        left = 12+416*i
        draw.text((left,6),title,fill="black",font=font)
        # Same light equation as the full plates. Show a common 4 km crop.
        south,east = np.gradient(z,50.)
        intensity = (.5*south+.5*east+np.sqrt(.5))/np.sqrt(1+south**2+east**2)
        crop = Image.fromarray(np.uint8(255*np.clip(intensity[80:160,70:150],0,1)))
        canvas.paste(crop.resize((400,400),Image.Resampling.NEAREST),(left,40))
        for r in [110,145]:
            draw.line((left,40+(r-80)*5+2,left+399,40+(r-80)*5+2),fill="#d58518",width=2)
        draw.line([(left+(x-70)*5+2,42+(y-80)*5) for y,x in receipt[key]["trace"]],fill="#0084ac",width=3)
        for y,x in np.argwhere(new):
            px,py = left+(x-70)*5+2,42+(y-80)*5
            draw.ellipse((px-5,py-5,px+5,py+5),outline="#c42762",width=2)
        draw.text((left,448),f"{int(new.sum())} new pits  /  {int(changed.sum())} redirected starts",fill="black",font=font)
    draw.text((12,492),"4 km detail   ·   Blue = tested descent     Amber = width survey limits     Red = new strict pits relative to previous hollow",fill="black",font=font)
    print(json.dumps(results,indent=2))
    canvas.save(HERE/"REACH-AUDIT.png")


if __name__ == "__main__":
    main()

