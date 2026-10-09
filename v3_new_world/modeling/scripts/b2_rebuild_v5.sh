#!/bin/bash
# RETIRED 2026-09-18. A second session was already driving the v5 rebuild through
# scripts/b2_rollout_v5.sh + scripts/b2_all_v5.sh when this one was written, and two drivers writing the
# same 250 MB npy files is how the truncated state file happened before. Use b2_all_v5.sh. Kept as a stub
# so nothing picks it up by name.
echo "b2_rebuild_v5.sh is retired - use: bash scripts/b2_all_v5.sh [BUDGET]" >&2; exit 1
