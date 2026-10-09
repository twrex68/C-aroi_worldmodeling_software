"""Contact sheet for the saved native topography previews, not a data transform."""
from PIL import Image, ImageDraw, ImageFont
from c1_registration_review_v1 import PROJECT

root=PROJECT/"ChatGPT/physical_model/outputs/native_topography_20260918_01"
files=sorted(root.glob("*_topography_preview.jpg"))
assert len(files)==10
page=Image.new("RGB",(2100,4*730),"#f2efe9")
draw=ImageDraw.Draw(page)
font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",25)
for i,path in enumerate(files):
    x=(i%3)*700;y=(i//3)*730
    with Image.open(path) as im:
        im.thumbnail((680,680));page.paste(im,(x+10,y+42))
    draw.text((x+15,y+8),path.name.replace("_topography_preview.jpg","").replace("_"," "),font=font,fill="black")
dest=root/"ALL_NATIVE_TOPOGRAPHY_PREVIEWS.jpg"
if dest.exists():raise FileExistsError(dest)
page.save(dest,quality=94)
print(dest)
