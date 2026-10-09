import json, os, collections
from pathlib import Path

MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
INT = MOD / "intermediates"
print("intermediates subdirs:", [p.name for p in INT.iterdir() if p.is_dir()])
RF = INT / "rf1"
dirs = [p for p in RF.iterdir() if p.is_dir()]
files = [p for p in RF.iterdir() if p.is_file()]
print(f"rf1: {len(dirs)} dirs, {len(files)} loose files")
keyc = collections.Counter()
has_rep = 0; nrep = []; sizes = {}
for d in dirs:
    tot = 0; n = 0
    for root, _, fs in os.walk(d):
        for f in fs:
            tot += os.path.getsize(os.path.join(root, f)); n += 1
    sizes[d.name] = (tot, n)
    reps = list(d.glob("report*.json")) + list(d.glob("*report*.json"))
    if reps:
        has_rep += 1
        try:
            r = json.loads(reps[0].read_text(encoding="utf-8"))
            if isinstance(r, dict):
                for k in r: keyc[k] += 1
        except Exception as e:
            keyc["<unreadable>"] += 1
    else:
        nrep.append(d.name)
print(f"dirs with a report json: {has_rep}; without: {len(nrep)}")
print("top report keys:", keyc.most_common(45))
print("total GiB:", sum(s for s, _ in sizes.values()) / 2**30)
print("no-report dirs (first 80):")
for n in sorted(nrep)[:80]:
    print(f"   {n}  {sizes[n][1]} files {sizes[n][0]/2**20:.1f} MiB")
print("loose file ext counts:", collections.Counter(p.suffix for p in files))
