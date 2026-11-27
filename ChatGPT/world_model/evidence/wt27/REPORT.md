# LP waterway and Riftlands software verification

The full contract suite passed **595 tests** with zero skips, failures or errors. All 70 recorded test-source hashes match the local terrain implementation in commit `38e56f2e6`. The added tests cover the waterway section constructor, cargo clearance, lake-bed precedence, checkpoint recovery and the rift-margin terrain blend. [Full software receipt](tests_r1/out/TESTS.json)

The companion geography round independently read back the full southern bed at 50 m spacing, the northern stage and bed at both confluences, twelve northern district windows and two nested land windows. It also located the southern section that first uses the trial upstream current allowance. [Geographic verification and scope](../wy27/REPORT.md)
