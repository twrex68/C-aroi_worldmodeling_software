"""B1 sweep look-test: hillshade montage of the pre-erosion base and each swept tile, 1:1 crop."""
import sys, glob, numpy as np, cv2, json
B="intermediates/rf1/b1"; SL="lp"
x,y,S=1543,1980,1500; cx,cy,C=int(sys.argv[1]) if len(sys.argv)>1 else 400,int(sys.argv[2]) if len(sys.argv)>2 else 400,600
def shade(h,kmpx=2.1462):
    gy,gx=np.gradient(h.astype(np.float32),kmpx*1000.0)
    az,alt=np.radians(315.),np.radians(40.)
    sl=np.arctan(np.hypot(gx,gy)); asp=np.arctan2(-gx,gy)
    v=np.sin(alt)*np.cos(sl)+np.cos(alt)*np.sin(sl)*np.cos(az-asp)
    v=np.clip(v,0,1)
    t=np.clip((h-h.min())/max(1,(np.percentile(h,99)-h.min())),0,1)
    col=np.stack([80+150*t,110+110*t,90+60*t],-1)
    return np.clip(col*(0.35+0.85*v[...,None]),0,255).astype(np.uint8)
base=np.load(f"{B}/{SL}_base_pre_erosion.npy")[y:y+S,x:x+S]
tiles=[("base (pre-erosion)",base)]
for f in sorted(glob.glob(f"{B}/tile_{SL}_d*_b*.npy")):
    tiles.append((f.split("tile_lp_")[1].replace(".npy",""),np.load(f)))
rows=[]
for nm,h in tiles:
    im=shade(h[cy:cy+C,cx:cx+C]).copy()
    cv2.putText(im,nm,(8,26),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,0,0),4); cv2.putText(im,nm,(8,26),cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,80),1)
    rows.append(im)
k=4 if len(rows)>4 else len(rows)
while len(rows)%k: rows.append(np.zeros_like(rows[0]))
grid=np.concatenate([np.concatenate(rows[i:i+k],1) for i in range(0,len(rows),k)],0)
cv2.imwrite(f"{B}/_sweep_montage.jpg",cv2.cvtColor(grid,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,92])
print("tiles",[t[0] for t in tiles],grid.shape)
