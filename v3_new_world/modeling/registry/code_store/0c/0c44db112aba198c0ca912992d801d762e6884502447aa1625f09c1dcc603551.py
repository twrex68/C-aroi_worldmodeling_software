"""S1 A1: numbered pass-candidate map on the RF1 overlay (for author review). args: SLUG"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
SL=sys.argv[1]; d=json.load(open(f"{SL}_rf1_stats.json")); im=Image.open(f"_extraction_rf1_{SL}.jpg").convert("RGB")
dr=ImageDraw.Draw(im); col={"range-range":(0,255,90),"range-lone":(0,230,255),"lone-lone":(255,255,255)}
try: f=ImageFont.truetype("DejaVuSans-Bold.ttf",20)
except Exception: f=ImageFont.load_default()
for k,(x,y,t) in enumerate(d["pass_xy"],1):
    x//=2; y//=2; dr.ellipse((x-11,y-11,x+11,y+11),outline=col[t],width=4); dr.text((x+13,y-12),str(k),fill=col[t],font=f,stroke_width=3,stroke_fill=(0,0,0))
im.save(f"_passes_rf1_{SL}.jpg",quality=88); print(SL,d["pass_types"])
