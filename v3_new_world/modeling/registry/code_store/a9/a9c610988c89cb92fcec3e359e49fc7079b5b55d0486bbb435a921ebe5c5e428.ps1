# v13 driver: builds every sheet whose outputs are not yet in the v3 generation.
# Detached-safe: appends to its own log; per-sheet guard skips finished sheets.
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
$gen = "C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1\heights_v13_20260920_v3"
$log = Join-Path $gen "_driver_log.txt"
$slugs = @('lp','alturasia','arisca_ulthwain','ela_tarem','kal_torith','kal_ushar','karas_guran','kethara','maris','sironia','polnaria')
foreach ($s in $slugs) {
    if (Test-Path (Join-Path $gen "${s}_elev_v13.json")) {
        Add-Content $log "SKIP $s (already published)"
        continue
    }
    # a partial triplet (npy/npz without the final json) is an interrupted save:
    # move it aside as evidence so the S7-06 guard does not deadlock
    $stamp = Get-Date -Format yyyyMMdd_HHmmss
    foreach ($f in @((Join-Path $gen "${s}_elev_v13.npy"),
                     (Join-Path $gen "${s}_elev_v13_aux.npz"))) {
        if (Test-Path $f) {
            $dest = "$f._partial_$stamp"
            Move-Item $f $dest
            Add-Content $log "PARTIAL $s : moved $(Split-Path $f -Leaf) aside (interrupted save)"
        }
    }
    Add-Content $log "BUILD $s $(Get-Date -Format HH:mm:ss)"
    python l3_heights_v13_v1.py --slug $s 2>&1 | Select-Object -Last 3 | Add-Content $log
}
Add-Content $log "DRIVER_DONE $(Get-Date -Format HH:mm:ss)"
