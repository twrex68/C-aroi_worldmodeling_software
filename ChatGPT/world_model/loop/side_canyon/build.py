"""Run one fixed sketch through the shared side-canyon operator and render it."""
from pathlib import Path
import sys
import hashlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from io import BytesIO

HERE = Path(__file__).resolve().parent
WORLD = HERE.parents[1]
sys.path.insert(0, str(WORLD.parent))
from world_model.terrain_side_canyon import carve, expose_minor_arm, rebuild_fork_wall, taper_spur, open_tributary_mouth, trunk_rows

# Independent sketches on distinct principal courses. Child paths begin on
# their parent centerlines. Both designs were set before judging the first.
def axis(parent, path, rise, width, grade, head=True):
    return dict(parent=parent,path=path,rise=rise,width=width,grade=grade,head=head)

layouts = {
    "first": ((574,339), [
        axis(None,[(83,137),(91,119),(103,107),(103,96),(111,82)],.055,100,.48,False),
        axis(0,[(111,82),(103,75),(95,64),(92,48),(79,38),(77,28)],.065,52,.52),
        axis(0,[(111,82),(126,78),(138,65),(152,60),(165,43),(163,29)],.050,72,.48),
        axis(2,[(138,65),(135,54),(126,45),(127,37)],.075,28,.56),
        axis(1,[(95,64),(82,59),(74,53)],.09,22,.64),
        axis(0,[(103,107),(118,103),(128,96),(136,93)],.09,36,.55),
        axis(2,[(152,60),(161,66),(174,65)],.09,24,.61)
    ]),
    "second": ((307,400), [
        axis(None,[(101,104),(96,113),(103,124),(109,137)],.054,95,.48,False),
        axis(0,[(109,137),(99,143),(91,154),(77,161),(68,175),(54,181)],.056,73,.48),
        axis(0,[(109,137),(119,149),(117,160),(128,173),(129,183)],.067,48,.53),
        axis(1,[(91,154),(90,167),(80,183),(82,191)],.072,31,.56),
        axis(1,[(77,161),(66,154),(59,154)],.09,23,.60),
        axis(2,[(117,160),(108,168),(106,179)],.085,27,.60),
        axis(0,[(103,124),(91,128),(78,128),(71,136)],.085,32,.54)
    ])
}

def shade(z, direction):
    y,x = np.gradient(z,50,50)
    light=(.70710678+.5*y+direction*.5*x)/np.sqrt(1+x*x+y*y)
    return np.uint8(255*np.clip(light,0,1))

def oblique(z):
    y,x=np.indices(z.shape)
    fig=plt.figure(figsize=(3.5,2.8),dpi=100)
    ax=fig.add_subplot(projection="3d")
    grey=shade(z,1)/255.
    ax.plot_surface(x*50,-y*50,z,facecolors=plt.cm.gray(grey),rstride=2,cstride=2,
                    linewidth=0,antialiased=False,shade=False)
    ax.view_init(elev=34,azim=-65)
    ax.set_zlim(z.min(),z.min()+1450)
    ax.set_box_aspect((10000,10000,1450),zoom=1.36)
    ax.set_proj_type("ortho")
    ax.set_axis_off()
    fig.subplots_adjust(0,0,1,1)
    buf=BytesIO()
    fig.savefig(buf,format="png")
    plt.close(fig)
    return Image.open(buf).convert("RGB")

def render(items,out,spur_detail=False):
    canvas=Image.new("RGB",(350*len(items),1355 if spur_detail else 1005),"white")
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",20)
    for i,(name,z) in enumerate(items):
        x=350*i
        draw.text((x+12,5),name,fill="black",font=font)
        for row,direction in enumerate((1,-1)):
            img=Image.fromarray(shade(z,direction)).resize((330,330),Image.Resampling.NEAREST)
            canvas.paste(img,(x+10,36+row*342))
        canvas.paste(oblique(z),(x,721))
        if spur_detail:
            draw.text((x+12,1007),"Lower-center detail · 4 km",fill="black",font=font)
            detail=shade(z,1)[98:179,60:141]
            canvas.paste(Image.fromarray(detail).resize((310,310),Image.Resampling.NEAREST),(x+20,1038))
    canvas.save(out)

if __name__=="__main__":
    name=sys.argv[1]
    (cy,cx),sketch=layouts[name]
    src=WORLD/"evidence/c01111/candidate_r1/out/LATEST-COMPLETE-50m.npz"
    with np.load(src) as f:
        z=(f["bedrock_m"]+f["cover_m"])[cy-100:cy+101,cx-100:cx+101][::-1]
    course = {"first":1, "second":0}[name]
    built=carve(z,sketch,(cy,cx),course)
    if name=="second":
        with np.load(HERE/"second-apron.npz") as saved:
            np.testing.assert_array_equal(saved["height_m"],built)
        # row | west rim, long floor, spur, short floor, east rim (columns)
        #     | their five elevations (m). The eastern recess closes first.
        profile = [
            [103,78,95,99,103,121,315,175,181,175,465],
            [114,74,93,97,101,121,539,290,298,292,738],
            [122,67,92,97,103,130,740,370,393,378,780],
            [130,61,89,99,107,125,880,483,531,460,899],
            [136,65,87,99,109,128,965,545,665,549,930],
            [143,60,83,97,112,127,1020,625,818,591,931],
            [149,55,77,94,110,132,1020,700,946,654,1090],
            [155,59,77,96,113,129,1030,755,1000,733,1115],
            [162,56,71,97,111,126,1035,798,1075,885,1130],
            [169,54,70,93,115,125,1000,869,1160,1040,1145],
            [177,53,73,90,113,125,960,941,1222,1170,1190],
            [185,53,72,92,113,125,990,995,1230,1180,1195],
        ]
        built=rebuild_fork_wall(z,built,profile,(cy,cx),course)
        with np.load(HERE/"second-rebuild.npz") as last_pass:
            np.testing.assert_array_equal(built,last_pass["height_m"])
        built=expose_minor_arm(z,built,profile,(cy,cx),course)
        with np.load(HERE/"second-minor.npz") as prior:
            np.testing.assert_array_equal(built,prior["height_m"])
        built=taper_spur(built,profile,(cy,cx),course)
        with np.load(HERE/"second-taper.npz") as prior:
            np.testing.assert_array_equal(built,prior["height_m"])
        before_mouth=built
        built=open_tributary_mouth(z,before_mouth,profile,(cy,cx),course)
        rr,cc=np.indices(z.shape)
        sections=np.asarray(profile)
        long_arm=np.interp(rr[:,0],sections[:,0],sections[:,2])[:,None]
        notch=(rr>=122)&(rr<=175)&(cc>=52)&(cc<=long_arm+6.)
        np.testing.assert_array_equal(built[notch],before_mouth[notch])
    rows = np.arange(z.shape[0])[:, None]
    trunk = trunk_rows((cy,cx), course, z.shape[1])
    opposite = rows >= trunk if name == "first" else rows <= trunk
    np.testing.assert_array_equal(built[opposite], z[opposite])
    assert np.isfinite(built).all() and np.max(z-built)>50
    assert np.array_equal(built[[0,-1]],z[[0,-1]]) and np.array_equal(built[:,[0,-1]],z[:,[0,-1]])
    np.savez_compressed(HERE/("second-mouth.npz" if name=="second" else "first.npz"),height_m=built,parent_m=z,center_row_col=(cy,cx),spacing_m=50)
    with np.load(HERE.parent/"canyon_references/grand-50m.npz") as f:
        ref=f["z"]
    last = "second-taper.npz" if name=="second" else "first-tiered.npz"
    with np.load(HERE/last) as f:
        previous=f["height_m"]
        np.testing.assert_array_equal(z,f["parent_m"])
    items=[("Original bend",z),("Previous tiered bank",previous),("Wall and floor revision",built)]
    target=("Grand Canyon reference",ref)
    if name=="second":
        items=[("Previous tapered spur",previous),("Reworked confluence",built)]
        render(items+[target],HERE/"second.png",spur_detail=True)
        render([("A",previous),("B",built),target],HERE/"second-review.png",spur_detail=True)
        with Image.open(HERE/"second-review.png") as sheet:
            sheet.crop((0,0,sheet.width,720)).save(HERE/"second-overview-review.png")
            overview = sheet.crop((0,0,sheet.width,369))
            overview.save(HERE/"mouth-nw-review.png")
            overview.paste(sheet.crop((0,378,sheet.width,708)),(0,36))
            overview.save(HERE/"mouth-ne-review.png")
    else:
        render(items+[target],HERE/"first.png")
        render([(label,items[k][1]) for label,k in zip("ABC",(1,2,0))]+[target],HERE/"first-review.png")
    print(name, (cy,cx), "maximum cut, metres",float((z-built).max()), "operator SHA256",
          hashlib.sha256((WORLD/"terrain_side_canyon.py").read_bytes()).hexdigest())
