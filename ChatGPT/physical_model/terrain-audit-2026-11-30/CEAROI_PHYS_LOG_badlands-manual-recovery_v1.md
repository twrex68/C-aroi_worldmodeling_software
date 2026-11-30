# Historical Badlands manual recovery

30 November 2026. Literature-only retrieval and reading during the terrain pause. The public CSDMS URL is `https://csdms.colorado.edu/w/images/Badlands.pdf`. The recovered item identifies itself as *Badlands: Basin & Landscape Dynamics, Documentation & Examples*, v1.0. It is a42-page manual, not the inaccessible Computers & Geosciences journal article. No publication year or personal authorship is inferred from the file name.

## Access and exact custody

The web PDF extractor timed out on the first route and reported a26,028,517-byte content length on the alternate CSDMS route. The first bounded CLI job, `au122/badpaper_r1`, retained a denied network socket. The authorized network retry, `badpaper_r2`, received HTTP200 PDF but refused to retain a body larger than its15MB ceiling. These access outcomes remain recorded. After the actual size was known, `badpaper_r3` used a30MB ceiling and recovered26,028,517bytes, SHA-256 `2771f7b37921dbc6f3d16b63739563b5f6f6310abb6ea1c719e1241e2eda570f`. No credentials, login, subscription bypass or contact with researchers was used.

Retained PDF: `F:/LP-terrain/ChatGPT/world_model/evidence/au122/badpaper_r3/out/CEAROI_PHYS_REF_badlands-primary-route-1_v1.pdf`. Per-page extracted text and the retrieval JSON are alongside. The immutable per-job worker snapshots distinguish the original15MB attempt from the later30MB attempt. A worker's successful exit here means it recorded access outcomes; the first two jobs did not recover a paper.

## Actual reading and limits

Root read all42 extracted pages, in bounded groups1-10,11-16,17-27,28-34 and35-42. The Poppler worker `badvisual_r1` rendered PDF pages11,13,14,28,30,33,36 and42; root viewed all eight. Their exact PNG identities are in `CEAROI_PHYS_LOG_paper-visual-custody_v2.json` in that job's output. Figure reading supports the P33 annotation's stated limits and is not an independent reproduction of a simulation. Embedded video, linked code, dependencies and external scientific references were not executed or silently counted as full readings.

P33 is the single substantive annotation in the process reference. It keeps this version-specific documentation separate from current API behavior, installation compatibility, independent validation, author acceptance and the missing P10 journal original. The visibly printed nonlinear timestep formula was not promoted to a validated numerical rule. No terrain, material parameter, L8 authority, canon or architectural choice changed.

Additional bounded searches did not recover the original Braun/Willett, Tucker/Hancock or Strahler1952 texts. CSDMS and CU Boulder still label the Tucker/Hancock item closed. The Berkeley66-page search hit is a semiring lecture with a brief Strahler illustration, not the complete hypsometry article; its later pages return to computer-science material. Those results do not close original-paper access debt.
