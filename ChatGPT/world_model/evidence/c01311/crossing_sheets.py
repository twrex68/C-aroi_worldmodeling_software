"""A common blind layout for the field, local receiver crossing and its profile."""
import secrets
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation, gaussian_filter


def sample_profiles(ref, spill, fields, original, journal, heads, principal, triples):
    z, fixed, rec, stage, ports = fields
    guard = fixed | ports | np.isfinite(stage)
    guard[515:561,384] = True
    for h in heads + principal:
        guard.flat[ref.route(rec, h, ports)] = True
    for terrain in (original, fields):
        bed, _, drain, _, outlet = terrain
        exceptions = np.flatnonzero(spill.raw_direction(bed, outlet) != drain)
        traced = np.zeros(drain.size,dtype=bool)
        for origin in exceptions:
            i = origin
            while not traced[i]:
                traced[i] = True
                i = drain[i]
        guard |= traced.reshape(guard.shape)
    guard = binary_dilation(guard, structure=np.ones((3,3),dtype=bool),iterations=2)
    source, middle, downstream = (triples[key] for key in ("source","middle","downstream"))
    y, x = np.unravel_index(middle,z.shape)
    ids = np.flatnonzero((y>=z.shape[0]//2) & (x<z.shape[1]//2) & ~guard.ravel()[middle])
    if not ids.size:
        raise ValueError("No NW editable frozen crossing")
    jump = triples["parent_jump"]
    rows = {}
    for p in (90,25,50,75):
        pct = float(np.percentile(jump[ids],p))
        chosen = ids[np.lexsort((source[ids],np.abs(jump[ids]-pct)))[0]]
        rows[str(p)] = [int(a[chosen]) for a in (source, middle, downstream)]
    journal["selection"] = {"definition":"NW parent-editable C-011 crossing centers. Nearest parent grade jump to percentile; donor ID breaks ties.",
                            "eligible":int(ids.size), "flat_indices_by_parent_percentile":rows}
    return rows


def packet_images(out, r, parent, candidate, anchor, refs, paths, profiles):
    from pathlib import Path
    from PIL import ImageFilter
    wall_shape = parent[0].shape
    source = {"parent":parent, "candidate":candidate, "anchor":anchor}
    # The damaged control smooths the terrain once and plots the same altered elevations.
    damaged_z = gaussian_filter(parent[0],9.)
    source["damaged"] = (damaged_z,r.paint(damaged_z[64:-64,64:-64][::-1]))
    w = 338
    width = 3*(w+14) + 14
    height = 1190
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",14)
    bold = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",16)
    tiny = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",11)
    points = {}
    for k, indices in profiles.items():
        y,x = np.unravel_index(indices,wall_shape)
        points[k] = np.column_stack((x-64,wall_shape[0]-65-y))
    center = points["90"][1]
    def box(size):
        left,top = np.clip(center-size//2,0,np.array(parent[1].size)-size).astype(int)
        return (left,top,left+size,top+size)
    region, inset = box(w),box(84)
    bounds = {}
    physical_x = {}
    for name, ids in profiles.items():
        samples = np.concatenate([z.ravel()[ids] for z,_ in source.values()])
        low, high = samples.min(),samples.max()
        pad = max((high-low)*.075,2.)
        bounds[name] = (float(low-pad),float(high+pad))
        physical_x[name] = np.r_[0,np.cumsum(np.linalg.norm(np.diff(points[name],axis=0),axis=1)*50.)]
    def chart(draw, origin, size, kind, level, large):
        left,top = origin
        ww,hh = size
        low,high = bounds[level]
        px = physical_x[level]
        vals = source[kind][0].ravel()[profiles[level]]
        coords = [(left+10+int(t/px[-1]*(ww-20)),top+hh-5-int((v-low)/(high-low)*(hh-10))) for t,v in zip(px,vals)]
        draw.rectangle((left,top,left+ww,top+hh),fill="#ffffff",outline="#b5b9b3")
        draw.line(coords,fill="#1c5366",width=3 if large else 2)
        for x,y in coords:
            draw.ellipse((x-2,y-2,x+2,y+2), fill="#12374a")
        if large:
            draw.text((left+4,top+2),f"{high:.0f} m",fill="#4c575c",font=tiny)
            draw.text((left+4,top+hh+2),"0 m",fill="#4c575c",font=tiny)
            draw.text((left+ww-40,top+hh+2),f"{px[-1]:.0f} m",fill="#4c575c",font=tiny)
    designs = {"main":{"parent":"parent","candidate":"candidate","anchor":"anchor"},
               "identical":{"copy1":"parent","copy2":"parent","copy3":"parent"},
               "damaged":{"intact1":"parent","intact2":"parent","damaged":"damaged"}}
    keys,blind=out/"keys",out/"blind"
    keys.mkdir()
    blind.mkdir()
    packets=[]
    for kind, materials in designs.items():
        order=list(materials)
        secrets.SystemRandom().shuffle(order)
        canvas=Image.new("RGB",(width,height),"#f8f6ef")
        draw=ImageDraw.Draw(canvas)
        for n, role in enumerate(order):
            material=materials[role]
            left=14+n*(w+14)
            im=source[material][1]
            draw.text((left,6),chr(65+n)+"    Valley at 50 m per pixel",font=bold,fill="#1c333a")
            canvas.paste(im.crop(region),(left,35))
            draw.rectangle((left+inset[0]-region[0],35+inset[1]-region[1],
                            left+inset[2]-region[0],35+inset[3]-region[1]),outline="#bf683a",width=1)
            draw.text((left,379),"Boxed crossing · native cells enlarged 4×",font=font,fill="#1c333a")
            zoom=im.crop(inset).resize((336,336),Image.Resampling.NEAREST)
            canvas.paste(zoom,(left,403))
            ticks = [(left+(x-inset[0])*4+2,403+(y-inset[1])*4+2) for x,y in points["90"]]
            # Mark the crossing with an open ring, leaving its actual pixels visible.
            cx,cy=ticks[1]
            draw.ellipse((cx-11,cy-11,cx+11,cy+11),outline="#d86d28",width=1)
            draw.text((left,746),"Circled crossing · longitudinal profile",font=font,fill="#1c333a")
            chart(draw,(left,770),(w-2,95),material,"90",True)
            for col,k in enumerate(("25","50","75")):
                lx=left+col*113
                draw.text((lx,886),"Crossing "+str(col+1),font=tiny,fill="#1c333a")
                chart(draw,(lx,903),(108,46),material,k,False)
            guide = refs[n]
            draw.text((left,959),f"Earth guide {guide['panel']} · {guide['reach']}",font=font,fill="#1c333a")
            with Image.open(paths[n]) as refimg:
                canvas.paste(refimg.convert("RGB"),(left,982))
        tag=secrets.token_hex(7)
        path=blind/(tag+".png")
        key=keys/(tag+".json")
        canvas.save(path)
        digest=r.verify.digest(path)
        r.write(key,dict(order=order,sheet_sha256=digest))
        packets.append(dict(kind=kind,sheet=str(path.relative_to(out)),key=str(key.relative_to(out)),order=order,sha256=digest))
    secrets.SystemRandom().shuffle(packets)
    r.write(out/"PACKETS.json",dict(review_box_xyxy=[int(v) for v in region],inset_box_xyxy=[int(v) for v in inset],
        native_spacing_m=50,zoom_magnification=4,profiles=profiles,ref_panels=[x["panel"] for x in refs],packets=packets))

