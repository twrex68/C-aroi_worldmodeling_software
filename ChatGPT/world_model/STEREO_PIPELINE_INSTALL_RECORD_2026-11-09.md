# Stereo pipeline install record, 9 November 2026

Install authorized by the author on 9 November ("Approve install"; R119-2 boundary). Runbook: `STEREO_PIPELINE_INSTALL_RUNBOOK_2026-11-09.md`. The integrator recorded this install in the root decision queue and AGENTS.md on 9 November.

## What was installed

| Item | Value |
|---|---|
| Host environment | WSL2, Ubuntu 24.04.5 LTS (distribution installed by the author, own Linux account), kernel 6.18.33.2-microsoft-standard-WSL2 |
| WSL resource cap | unchanged existing `.wslconfig`: memory 12 GB, 4 processors, swap 0 |
| Software | Ames Stereo Pipeline 3.7.0, official precompiled Linux build |
| Release asset | `StereoPipeline-3.7.0-2026-06-08-x86_64-Linux.tar.bz2` from https://github.com/NeoGeographyToolkit/StereoPipeline/releases/tag/3.7.0 |
| Size | 649,011,566 bytes |
| SHA-256 | `46ac51b282ca1b90e7089f6bb808d7cff548953eeab6c36cb12334089b2706d2` (matches the GitHub release digest; verified twice with `sha256sum -c`) |
| Location | `~/opt/StereoPipeline-3.7.0-2026-06-08-x86_64-Linux` inside the Ubuntu home (the downloaded archive is kept in `~/opt/asp_download_3.7.0/`) |
| Admin rights | none used; no apt packages, no Windows changes |

## Deviations from the runbook

- **Tarball instead of conda.** The ASP documentation offers both. The self-contained official build needs no conda, no package solver and no admin rights, and is pinned by version and checksum; the conda route also pulls in the ISIS planetary toolkit, which the SPOT-5 workflow does not use. Same version (3.7.0).
- **Extraction with Python.** Fresh Ubuntu has no `bzip2`, and installing it needs sudo. The archive was extracted with Ubuntu's own Python `tarfile` module (filter `tar`), which reads bzip2 natively.
- **Sudo not used.** The author offered the WSL sudo password; it was not used, because entering passwords is outside what this agent does. Any later system package step is run by the author.

## Verification

- Extracted size: 2.2 GB.
- Tools present and executable: `stereo`, `parallel_stereo`, `bundle_adjust`, `point2dem`, `pc_align`, `mapproject`, `add_spot_rpc`.
- Version output: "NASA Ames Stereo Pipeline 3.7.0, Build ID: 4d34ce366, Build date: 2026-06-08" (stereo, point2dem and pc_align).
- **Functional smoke test (passed):** a synthetic 60 x 60 point hill in UTM 33N (EPSG:32633, 10 m spacing) and a copy shifted +3 m east, -2 m north, +1.5 m up. `point2dem --tr 10` produced a DEM GeoTIFF; `pc_align --max-displacement 20` recovered the shift as North-East-Down (2.0010, -3.0012, 1.5000) m, i.e. the exact inverse, with residual errors of about 6e-5 m at the 50th percentile. The test folder was deleted afterwards.
- The first scripted run ended with exit code 141 after the version checks: a SIGPIPE from `head` under `set -o pipefail`, not a tool failure; the follow-up smoke test ran clean.
- Not tested yet: `stereo` and `bundle_adjust` on real imagery. ASP's own SPOT-5 example needs a downloaded HRS pair; that is the first production step under the runbook.

## Not done here

No SPOT-5 data has been downloaded and no DSM has been built; that is production work after discovery, following the runbook's per-footprint procedure.

## Integration readback, 9 November 2026

The registered WSL distribution is `Ubuntu-24.04`. An initial read-only check against `Ubuntu` returned `Wsl/Service/WSL_E_DISTRO_NOT_FOUND`; listing distributions resolved the name without changing WSL. A fresh archive SHA-256 equals the digest above; installed `stereo --version` reports 3.7.0 / 4d34ce366. Retained apparent sizes from `du -sb`: installation 2,272,514,650 bytes; archive directory 649,011,566 bytes. These are conservatively charged to retention, including directory/symlink overhead. This integration did not rerun the deleted synthetic smoke test or run real imagery. Its original functional results remain reported evidence, not an independent replay. Original smoke-test timing and deleted output sizes remain unmeasured. Receipt: `evidence/stereo_install_integration_20261109.json`.
