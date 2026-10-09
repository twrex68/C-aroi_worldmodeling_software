"""make_island_areas_v2.py -- c1_island_areas_v2.py = v1 + the Polnaria match (2026-10-01).

v1's one tracked attempt (run 20261001T084611, rc 1) stopped on Polnaria before writing anything: Polnaria's eight
gazetteer islands carry a ledger latitude and pixel count but no longitude (the S9 ledger on the azeq sheet). v2: when a
gazetteer row has no longitude, the distance term is the latitude difference alone (a lower bound of the true distance)
and the size term compares pixel counts (the ledger's n_px against the body's px -- the same sheet lineage), so the twin
1,400 sq mi islands at 80.05 / 80.06 S are told apart by size. Every other path is v1's.

usage: python make_island_areas_v2.py [--check]
"""
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SRC = HERE / "c1_island_areas_v1.py"
DST = HERE / "c1_island_areas_v2.py"
REPS = [
    ('''"""c1_island_areas_v1.py -- every island's area REMEASURED''',
     '''"""c1_island_areas_v2.py -- v1 + the Polnaria match: a gazetteer row without a ledger longitude (Polnaria's eight) is
matched by latitude and pixel count (v1 stopped there). -- v1's text follows.
c1_island_areas_v1.py -- every island's area REMEASURED'''),
    ('''        gz_c = [gg for gg in gaz.values() if gg.get("continent") == CONT[slug] and (gg.get("ledger") or {}).get("lat") is not None]''',
     '''        gz_c = [gg for gg in gaz.values() if gg.get("continent") == CONT[slug] and (gg.get("ledger") or {}).get("lat") is not None]
        KM_PER_DEG = float(gc_km(0.0, 0.0, 1.0, 0.0))'''),
    ('''                r_i = float(np.sqrt(km2[i] / np.pi))
                dkm = gc_km(float(blat[i - 1]), float(blon[i - 1]), float(lg["lat"]), float(lg["lon"]))
                if dkm > r_i + MATCH_KM:
                    continue
                pen = 30.0 * abs(np.log(max(km2[i], 1e-3) / a_old)) if a_old else 0.0''',
     '''                r_i = float(np.sqrt(km2[i] / np.pi))
                if lg.get("lon") is None:   # v2: latitude only (a lower bound) + the pixel count
                    dkm = abs(float(blat[i - 1]) - float(lg["lat"])) * KM_PER_DEG
                    if dkm > r_i + MATCH_KM:
                        continue
                    pen = 30.0 * abs(np.log(max(px[i], 1) / float(lg["n_px"]))) if lg.get("n_px") else (
                        30.0 * abs(np.log(max(km2[i], 1e-3) / a_old)) if a_old else 0.0)
                    pairs.append((dkm + pen, dkm, gg["id"], i))
                    continue
                dkm = gc_km(float(blat[i - 1]), float(blon[i - 1]), float(lg["lat"]), float(lg["lon"]))
                if dkm > r_i + MATCH_KM:
                    continue
                pen = 30.0 * abs(np.log(max(km2[i], 1e-3) / a_old)) if a_old else 0.0'''),
    ('''            lg = gg["ledger"]
            dd = [(gc_km(float(blat[i - 1]), float(blon[i - 1]), float(lg["lat"]), float(lg["lon"])), i) for i in range(1, n + 1)]''',
     '''            lg = gg["ledger"]
            if lg.get("lon") is None:
                dd = [(abs(float(blat[i - 1]) - float(lg["lat"])) * KM_PER_DEG, i) for i in range(1, n + 1)]
            else:
                dd = [(gc_km(float(blat[i - 1]), float(blon[i - 1]), float(lg["lat"]), float(lg["lon"])), i) for i in range(1, n + 1)]'''),
    ('''    res = dict(producer="c1_island_areas_v1.py",''', '''    res = dict(producer="c1_island_areas_v2.py",'''),
]


def build():
    s = SRC.read_text(encoding="utf-8")
    for old, new in REPS:
        n = s.count(old)
        assert n == 1, f"anchor count {n}: {old[:70]!r}"
        s = s.replace(old, new, 1)
    return s


if __name__ == "__main__":
    out = build()
    if "--check" in sys.argv:
        cur = DST.read_text(encoding="utf-8") if DST.exists() else None
        print("identical" if cur == out else "DIFFERENT", DST)
    else:
        if DST.exists():
            raise SystemExit(f"REFUSED: {DST} exists (use --check)")
        DST.write_text(out, encoding="utf-8", newline="\n")
        print("wrote", DST)
    print("src sha256", hashlib.sha256(SRC.read_bytes()).hexdigest(), SRC.name)
    print("out sha256", hashlib.sha256(out.encode("utf-8")).hexdigest(), DST.name)
