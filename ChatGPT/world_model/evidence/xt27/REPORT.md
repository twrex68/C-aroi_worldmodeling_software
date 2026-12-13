# D-111 terrain and inland waterway software verification

The full contract suite passed **586 tests** with zero skips, failures or errors. The 68 test-source hashes agree with the terrain implementation in local commit `15bc6555d`. The numerical solver was available. [Final suite receipt](tests_r2/out/TESTS.json)

The first run found that the new inland navigation profile lacked a classification in the profile index. Its world-policy classification was added and the 16 focused profile and terrain binding checks passed. The complete second run passed with the corrected index. [Initial suite receipt](tests_r1/out/TESTS.json) · [Production profile index](../../profiles/INDEX.json)

The separate native checks exercised 38 ordinary district windows, verified the exact eight patch footprints, preserved the earlier controls, and screened the existing waterway designs for two loaded cargo vessels. [Terrain and waterway measurements](../xp27/REPORT.md)
