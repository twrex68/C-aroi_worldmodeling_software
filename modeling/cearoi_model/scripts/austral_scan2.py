import sys, json
import numpy as np
from scipy import ndimage
sys.path.insert(0,'.')
from helpers_v11 import *
land=np.load('g9_land_v11.npy')
lab,n=ndimage.label(land,np.ones((3,3)))
sizes=ndimage.sum(land,lab,np.arange(1,n+1))
pol=int(np.argmax(sizes))+1
CELL_SQMI=(DEG_PER_ROW*MI_PER_DEG)**2
for MINC in (200,2000,20000):
    big=np.zeros(n+1,bool)
    for i in range(n): 
        if sizes[i]>=MINC: big[i+1]=True
    big[pol]=False
    barrier=big[lab]
    rows=[]
    for d in np.arange(0,360,0.5):
        c=int(col_of_lon(d)); pr=np.where(lab[:,c]==pol)[0]
        if len(pr)==0: continue
        top=pr.min(); nb=np.where(barrier[:top,c])[0]
        if len(nb)==0: continue
        rows.append((d,float(lat_of_row(top)),float(lat_of_row(nb.max())),(top-nb.max()-1)*DEG_PER_ROW*MI_PER_DEG))
    if not rows: 
        print("min component %d cells: no barrier anywhere -> passage open all the way round"%MINC); continue
    rows.sort(key=lambda r:r[3])
    g=np.array([r[3] for r in rows])
    print("\n=== barriers >= %d cells (~%.0fk sq mi) ==="%(MINC,MINC*CELL_SQMI/1000))
    print(f"{'lon':>7}{'Polnaria N':>12}{'barrier S':>11}{'gap (mi)':>10}")
    for d,p,o,gg in rows[:6]: print(f"{d:>7.1f}{p:>12.1f}{o:>11.1f}{gg:>10.0f}")
    print("  narrowest %.0f mi at lon %.1fE   (canon: 939 mi at 38.5E)"%(rows[0][3],rows[0][0]))
    byd={r[0]:r for r in rows}
    d=min(byd,key=lambda x:abs(x-38.5)); r=byd[d]
    print("  at lon %.1fE: gap %.0f mi (Polnaria %.1fN, barrier %.1fN)"%(d,r[3],r[1],r[2]))
