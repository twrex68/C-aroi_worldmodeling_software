"""Chain v5 = chain v4 + the sea-cliff collapse after Stage F (R108-1; Agent L's l3_sea_cliff_collapse_v1), the 1,100 m gate on
the final surface (c1_sea_cliff_check_v2), the ROLLOUT_UPSTREAM_TAG option (reuse a candidate's Stage D / seam / E / F folders and
write the collapse onward under a new tag), and the plates published to S12_rollout_v3. A string patch with asserted anchors."""
import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
src = io.open("c1_s12_rollout_v4.sh", encoding="utf-8").read()
reps = [
    ("# S12 ROLLOUT chain v4 (2026-09-29 23:3x, audit F66):",
     "# S12 ROLLOUT chain v5 (2026-10-01, R108-1 / audit F72): chain v4 + the SEA-CLIFF COLLAPSE after Stage F (l3_sea_cliff_collapse_v1:\n"
     "#   where a water-facing drop exceeds 1,100 m (R107-7) the shore falls to the limit with a 35 deg talus back to the ground; sea\n"
     "#   coasts, fjord sides, lake shores), the integrity pass on the collapsed array, the 1,100 m GATE on the final surface\n"
     "#   (c1_sea_cliff_check_v2), ROLLOUT_UPSTREAM_TAG (reuse an existing candidate's mountain_lem / seam_grade / glacial / heights_v17\n"
     "#   folders by their tag -- with ROLLOUT_FIELD / ROLLOUT_FR for its field and fjord regions -- and write the collapse onward under\n"
     "#   the new tag: the collapse-only refit), ROLLOUT_INVENTORY (the island contract's inventory, R108-4), and the plates to\n"
     "#   S12_rollout_v3. v4's text follows.\n"
     "# S12 ROLLOUT chain v4 (2026-09-29 23:3x, audit F66):"),
    ('INVENTORY="$RF/island_inventory_20260926_v2/inventory.json"',
     'INVENTORY="${ROLLOUT_INVENTORY:-$RF/island_inventory_20260926_v2/inventory.json}"   # v5: R108-4 (the three islands) may name inventory v3'),
    ('PUB="S12_rollout_v2"', 'PUB="S12_rollout_v3"'),
    ('FLD="$RF/uplift_field_${G}_$slug"; LEM="$RF/mountain_lem_${G}_$slug"; SG="$RF/seam_grade_${G}_$slug"; GLA="$RF/glacial_${G}_$slug"',
     'UG="${ROLLOUT_UPSTREAM_TAG:-$G}"                           # v5: the tag of the Stage D / seam / E / F folders (default = this tag)\n'
     'FLD="$RF/uplift_field_${G}_$slug"; LEM="$RF/mountain_lem_${UG}_$slug"; SG="$RF/seam_grade_${UG}_$slug"; GLA="$RF/glacial_${UG}_$slug"'),
    ('V17="$RF/heights_v17_${G}_$slug"; INT="$RF/drainage_integrity_${G}_$slug"; QA="$RF/routing_qa_${G}_$slug"',
     'V17="$RF/heights_v17_${UG}_$slug"; INT="$RF/drainage_integrity_${G}_$slug"; QA="$RF/routing_qa_${G}_$slug"\n'
     'CC="$RF/sea_cliff_collapse_${G}_$slug"; SCC="$RF/sea_cliff_check_v2_${G}_$slug"   # v5'),
    ('  [ -d "$INT" ] || [ ! -d "$V17" ] || step "integrity_$slug"',
     '  [ -d "$CC" ] || [ ! -d "$V17" ] || step "sea_cliff_collapse_$slug" $T --authority "R107-7 (the illiriac sea-cliff limit, 1,100 m); R108-1 (ADQ-151 a: applied as collapse)" --why "the 1,100 m sea-cliff limit applied as collapse after Stage F, $slug: talus 35 deg from the cliff tops; sea coasts, fjord sides, lake shores" \\\n'
     '    -- l3_sea_cliff_collapse_v1.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --partition $PART --field "$FLD" --out "$CC" --limit-m 1100 --talus-deg 35\n'
     '  [ -d "$INT" ] || [ ! -d "$CC" ] || step "integrity_$slug"'),
    ('    -- l3_drainage_integrity_v4.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --partition $PART --field "$FLD" --out "$INT"',
     '    -- l3_drainage_integrity_v4.py --slug $slug --heights "$CC/${slug}_elev_collapsed.npy" --partition $PART --field "$FLD" --out "$INT"'),
    ('  [ -d "$PLR" ] && [ -d "$HCC" ] && break',
     '  [ -d "$SCC" ] || [ ! -d "$INT" ] || step "sea_cliff_check_$slug" $T --authority "R107-7; R108-1" --why "the 1,100 m sea-cliff gate on the final surface, $slug" \\\n'
     '    -- c1_sea_cliff_check_v2.py --slug $slug --heights "$INT/${slug}_elev_integrity.npy" --partition $PART --out "$SCC"\n'
     '  [ -d "$PLR" ] && [ -d "$HCC" ] && [ -d "$SCC" ] && break'),
    ('if [ -d "$PLR" ] && [ -d "$HCC" ]; then echo "== ROLLOUT $slug $G DONE',
     'if [ -d "$PLR" ] && [ -d "$HCC" ] && [ -d "$SCC" ]; then echo "== ROLLOUT $slug $G DONE'),
    ('usage: bash c1_s12_rollout_v4.sh', 'usage: bash c1_s12_rollout_v5.sh'),
]
out = src
for old, new in reps:
    n = out.count(old); assert n == 1, f"anchor count {n}: {old[:80]!r}"
    out = out.replace(old, new, 1)
io.open("c1_s12_rollout_v5.sh", "w", encoding="utf-8", newline="\n").write(out)
print("wrote c1_s12_rollout_v5.sh", len(out), "bytes;", len(reps), "replacements")
