"""
make_chain.py -- generate a tagged copy of the whole pipeline, instead of hand-editing one.

WHY THIS EXISTS (efficiency lesson, 2026-09-14). Every version from v17 to v20 was produced by
copying eight scripts and search-replacing the version string by hand. That cost a round of
mechanical edits per version, and it leaked: three separate runs printed "wrote
l5_winds_v13.npz" while writing v19, because the print string was not part of the pattern I
replaced. A generator does the same substitution exactly, records what it did, and makes a
version cost one command instead of eight edits.

IT ALSO CATCHES STALE VERSION LITERALS, which is not a nicety. Building this found that
l4_thermocline_*.py has carried

    SRC = os.environ.get("L4SRC", "l4_ocean_v13.npz")

since v17. Unless L4SRC was set in the environment -- and it never was in the v17-v20 runs --
every thermocline since v17 was built on the V13 barotropic streamfunction, not the one the
island-rule solve had just produced. The ocean solve ran, printed its transports, and was then
ignored by the step that consumes it. The generator now rewrites every chain-internal version
literal and REFUSES to emit a chain that still references another version's artifact.

It also takes the BATHYMETRY as a parameter, which is what the v21 question needs: the same
physics run on a different sea floor, with nothing else different, so the comparison is clean.

USAGE
    python3 make_chain.py v21 g9_bathy_v13.npy        # open north, no sea walls
    python3 make_chain.py v22 g9_bathy_v15.npy        # walls, for a matched re-run

Writes chain_<TAG>/ with every script retargeted, plus chain_<TAG>/PROVENANCE.json recording
the source files, their hashes, the bathymetry, and the substitutions applied.
"""
import hashlib, json, os, re, shutil, sys

SRC_TAG = "v20"
# L1-L3 inputs are shared across every chain and keep their own version numbers.
EXTERNAL = ("g9_land_v11b", "g9_water_class_v11b", "labels_v11b", "v11b_component_registry",
            "v11_registration", "g9_elev_v13", "g9_d2land_v13", "l3_glyphs_v13",
            "north_basins_v13", "ebm_seasonal_v13", "helpers_v11")
CHAIN = ("ebm", "ebm_2d", "ebm_zonal", "q_ocean", "l5_winds", "thermo_constants", "l4_ocean",
         "l4_thermocline", "l4_advect_relax", "sst_overturning", "sea_temperature",
         "coast_climate", "find_oceanic_coasts", "pw_ceiling")

SCRIPTS = ["ebm_%s.py", "ebm_2d_%s.py", "q_ocean_%s.py", "l5_winds_%s.py", "thermo_constants_%s.py",
           "l4_ocean_%s_islands.py", "l4_thermocline_%s.py", "l4_advect_relax_%s.py",
           "sst_overturning_%s.py", "sea_temperature_%s.py", "coast_climate_%s.py",
           "find_oceanic_coasts_%s.py"]

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    tag, bathy = sys.argv[1], sys.argv[2]
    out = "chain_%s" % tag
    os.makedirs(out, exist_ok=True)
    prov = {"tag": tag, "bathymetry": bathy, "source_tag": SRC_TAG, "files": []}
    for pat in SCRIPTS:
        src = pat % SRC_TAG
        if not os.path.exists(src):
            print("   skip (absent): %s" % src); continue
        txt = open(src).read()
        h = hashlib.sha256(txt.encode()).hexdigest()[:16]
        # 1. every chain-internal filename, INCLUDING the ones inside print strings
        txt = txt.replace("_%s" % SRC_TAG, "_%s" % tag)
        # 2. any chain artifact still carrying another version's number, wherever it appears
        # NO trailing \b here. "_" is a word character, so r"sst_overturning_v\d+\b" does NOT
        # match inside "sst_overturning_v17_report.json" -- which is exactly how q_ocean kept a
        # v17 default through the first generated chain, and how the stale check below missed
        # it. Match the version number and stop.
        for base in CHAIN:
            txt = re.sub(r'%s_v\d+' % base, "%s_%s" % (base, tag), txt)
        # 3. the bathymetry, which is the whole point of the parameterisation
        txt = re.sub(r'g9_bathy_v\d+\.(npy|npz)', bathy, txt)
        # 4. the hard-coded container path the archival scripts insert: point it at the
        # generated chain's own directory so it runs wherever it is unpacked. (A first version
        # of this wrapped the path in os.environ.get(...) and left the parenthesis unbalanced,
        # which every generated script then failed to parse -- hence the syntax check below.)
        txt = re.sub(r'sys\.path\.insert\(0,\s*"[^"]*"\)',
                     'sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))', txt)
        if "sys.path.insert" in txt and "import os" not in txt.split("import numpy")[0]:
            txt = txt.replace("import numpy as np", "import os\nimport numpy as np", 1)
        dst = os.path.join(out, pat % tag)
        open(dst, "w").write(txt)
        prov["files"].append({"src": src, "src_sha256_16": h, "dst": pat % tag})
        print("   %-34s -> %s" % (src, dst))
    # every generated file must at least PARSE before anything is run
    import py_compile
    for e in prov["files"]:
        try:
            py_compile.compile(os.path.join(out, e["dst"]), doraise=True)
        except Exception as ex:
            sys.exit("ABORT: generated %s does not compile: %s" % (e["dst"], ex))

    # REFUSE to ship a chain that still points at another version's artifact.
    stale = []
    for e in prov["files"]:
        body = open(os.path.join(out, e["dst"])).read()
        for m in re.finditer(r'([a-z0-9_]+?)_v(\d+)', body):
            name, ver = m.group(1), m.group(2)
            if name in EXTERNAL or ("%s_v%s" % (name, ver)) in EXTERNAL:
                continue
            if name in CHAIN and ver != tag.lstrip("v"):
                stale.append("%s: %s_v%s" % (e["dst"], name, ver))
    prov["stale_refs"] = sorted(set(stale))
    if stale:
        print("\nREFUSING: %d stale cross-version references remain:" % len(set(stale)))
        for s_ in sorted(set(stale))[:20]:
            print("   " + s_)
        json.dump(prov, open(os.path.join(out, "PROVENANCE.json"), "w"), indent=2)
        sys.exit(1)
    json.dump(prov, open(os.path.join(out, "PROVENANCE.json"), "w"), indent=2)
    print("\nwrote %s/ (%d scripts) with PROVENANCE.json" % (out, len(prov["files"])))
    print("bathymetry for this chain: %s" % bathy)

if __name__ == "__main__":
    main()
