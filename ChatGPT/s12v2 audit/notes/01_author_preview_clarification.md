# Author clarification about preview resolution

During this audit the author clarified: “current rendering is hiding detail due to it not being an 8k render but a preview”.

This supersedes any implication in the preliminary reviewer notes that overview downsampling is a defect in terrain production. Those notes are preserved as the original observations, not silently rewritten. The final audit must distinguish expected preview reduction from defects that persist in native crops and actual elevation arrays. Full 8K rendering remains the scheduled final presentation step after the stitch, not a reason to recompute the terrain.

The independent palette ranges and independent physical-scale resizing in diagnostic comparisons remain reproducible code facts. They affect the fairness of reference comparisons even at higher output resolution, but do not establish deficient terrain. The render experiment demonstrates visibility differences only. The final recommendation must prioritize physical morphology and authored requirements after checking native crops, and must not recommend changing heights to compensate for a preview.
