import numpy as np

RF = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1"
part_dir = RF + r"\partition_20260925_v17e_ela_tarem"
P = np.load(part_dir + r"\ela_tarem_partition.npz")

y0, x0, h, w = 7186, 3691, 400, 400
cls_core = P["cls"][y0:y0+h, x0:x0+w]

# block-reduce by 8 -> 50x50, taking the mode (most common value) in each 8x8 block
import collections
b = 8
H2, W2 = h // b, w // b
sym = {0: '.', 5: 'L', 6: 'h', 12: ' ', 1: 'F', 2: 'K', 3: 'C', 4: 'R', 7: 'p', 8: 'v', 9: 'x', 10: 'r', 11: 'm'}
rows = []
for i in range(H2):
    row = []
    for j in range(W2):
        blk = cls_core[i*b:(i+1)*b, j*b:(j+1)*b]
        vals, counts = np.unique(blk, return_counts=True)
        mode = vals[np.argmax(counts)]
        row.append(sym.get(int(mode), '?'))
    rows.append(''.join(row))
print("legend: .=ocean(0) L=lone(5) h=hill(6) (space)=plain(12) F=fjord(1) K=lake(2) C=channel(3) R=range(4) p=pass_auth(7) v=valley(8) x=pass_corridor(9) r=rift(10) m=margin(11)")
print(f"core window y0={y0} x0={x0} h={h} w={w}; each ascii cell = {b}x{b} native cells (~{b*1.17:.1f} km)")
print("row 0 = y0 (top=north-ish per array convention), col 0 = x0")
for i, r in enumerate(rows):
    print(f"{i*b:4d} {r}")
