"""B1 look-test montage: 1:1 hillshade crops of any set of tile .npy files next to the pre-erosion base.
args: SLUG TILEX TILEY CROPX CROPY CROPSIZE OUTNAME GLOB..."""
import sys, glob, numpy as np, cv2
SL=sys.argv[1]; TX,TY=int(sys.argv[2]),int(sys.argv[3]); cx,cy,C=int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
out=sys.argv[7]; pats=sys.argv[8:]; B="intermediates/rf1/b1"
def shade(h,kmpx=2.1462,ve=2.2):
    gy,gx=np.gradient(h.astype(np.float32),kmpx*1000.0)
    az,alt=np.radians(315.),np.radians(35.)
    s=np.arctan(np.hypot(gx,gy)*ve); a=np.arctan2(-gx,gy)
    v=np.clip(np.sin(alt)*np.cos(s)+np.cos(alt)*np.sin(s)*np.cos(az-a),0,1)
    t=np.clip((h-np.percentile(h,2))/max(1,np.percentile(h,99)-np.percentile(h,2)),0,1)
    col=np.stack([70+160*t,105+115*t,85+65*t],-1)
    return np.clip(col*(0.25+0.95*v[...,None]),0,255).astype(np.uint8)
items=[("base (pre-erosion)",np.load(f"{B}/{SL}_base_pre_erosion.npy")[TY:TY+1500,TX:TX+1500])]
for p in pats:
    for f in sorted(glob.glob(f"{B}/{p}")): items.append((f.split("/")[-1].replace(".npy","").replace(f"tile_fluv_{SL}_",""),np.load(f)))
tiles=[]
for nm,h in items:
    im=shade(h[cy:cy+C,cx:cx+C]).copy()
    cv2.putText(im,nm,(8,26),cv2.FONT_HERSHEY_SIMPLEX,0.65,(0,0,0),5); cv2.putText(im,nm,(8,26),cv2.FONT_HERSHEY_SIMPLEX,0.65,(255,255,90),1)
    tiles.append(im)
k=3 if len(tiles)>4 else 2
while len(tiles)%k: tiles.append(np.zeros_like(tiles[0]))
g=np.concatenate([np.concatenate(tiles[i:i+k],1) for i in range(0,len(tiles),k)],0)
cv2.imwrite(f"{B}/{out}",cv2.cvtColor(g,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,92]); print(out,g.shape,[t[0] for t in items])
