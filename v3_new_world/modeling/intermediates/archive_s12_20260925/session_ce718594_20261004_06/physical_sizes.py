import os, csv, json, time, collections, sys
ROOT = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"
MOD = os.path.join(ROOT, "v3_new_world", "modeling")
RF = os.path.join(MOD, "intermediates", "rf1")
ARCH = os.path.join(MOD, "intermediates", "archive_s12_20260925")
SESS = os.path.join(ARCH, "session_4a6a0a52_20261001_03")
tri = {r["entry"]: r["klass"] for r in csv.DictReader(open(os.path.join(MOD, "registry", "RETENTION_TRIAGE_20261003_v1.csv"), encoding="utf-8"))}

def area(p):
    if p.startswith(SESS): return "archive_session"
    if p.startswith(ARCH): return "archive_top"
    if p.startswith(RF):
        rel = p[len(RF) + 1:]; top = rel.split(os.sep)[0]
        return "rf1_" + tri.get(top, "other")
    return "other_project"

t0 = time.time()
inodes = {}           # (dev, ino) -> [size, nlink, set(areas), count_seen]
per_area_apparent = collections.Counter()
n = 0
for dp, dn, fn in os.walk("\\\\?\\" + ROOT):
    for f in fn:
        p = os.path.join(dp, f)
        try:
            st = os.stat(p)
        except OSError:
            continue
        n += 1
        a = area(p[4:])
        per_area_apparent[a] += st.st_size
        k = (st.st_dev, st.st_ino)
        if k in inodes:
            inodes[k][2].add(a); inodes[k][3] += 1
        else:
            inodes[k] = [st.st_size, st.st_nlink, {a}, 1]
phys_total = sum(v[0] for v in inodes.values())
# exclusive bytes per area: inodes seen only in that area AND all links seen (nlink == count)
excl = collections.Counter(); shared = collections.Counter(); unseen_links = collections.Counter()
for (dev, ino), (sz, nl, areas, cnt) in inodes.items():
    if len(areas) == 1 and nl == cnt:
        excl[next(iter(areas))] += sz
    else:
        for a in areas:
            shared[a] += sz
        if nl > cnt:
            for a in areas: unseen_links[a] += sz
# archive_top excluding the duplicated agent_I: how much is exclusive to archive_top?
out = dict(files=n, unique_inodes=len(inodes), physical_total_gb=round(phys_total / 1e9, 1),
           apparent_by_area_gb={k: round(v / 1e9, 1) for k, v in per_area_apparent.items()},
           exclusive_by_area_gb={k: round(v / 1e9, 1) for k, v in excl.items()},
           shared_by_area_gb={k: round(v / 1e9, 1) for k, v in shared.items()},
           bytes_with_links_outside_project_gb={k: round(v / 1e9, 1) for k, v in unseen_links.items()},
           seconds=round(time.time() - t0))
# what would be freed by deleting whole areas (exclusive bytes + shared bytes whose other links are all in the deleted set)
def freed_if_deleted(areas_del):
    tot = 0
    for (dev, ino), (sz, nl, areas, cnt) in inodes.items():
        if areas <= set(areas_del) and nl == cnt:
            tot += sz
    return round(tot / 1e9, 1)
out["freed_if_archive_all_moved_gb"] = freed_if_deleted({"archive_top", "archive_session"})
out["freed_if_rf1_MOVE_RECORD_moved_gb"] = freed_if_deleted({"rf1_MOVE", "rf1_RECORD"})
out["freed_if_both_gb"] = freed_if_deleted({"archive_top", "archive_session", "rf1_MOVE", "rf1_RECORD"})
out["freed_if_archive_top_agentI_deleted_gb"] = None
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "physical_sizes.json"), "w"), indent=1)
