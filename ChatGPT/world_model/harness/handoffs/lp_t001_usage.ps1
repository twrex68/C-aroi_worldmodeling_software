# Read-only meter for a dedicated, fresh LP-T001 chat. All tokens in that chat count.
[CmdletBinding()]
param([long]$AfterTotal = 0)
$ErrorActionPreference = 'Stop'
$thread = $env:CODEX_THREAD_ID
if (-not $thread -or $thread -notmatch '^[0-9a-fA-F-]{36}$') {
    throw 'Current Codex thread ID is unavailable.'
}
$codexDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
$pattern = Join-Path $codexDir "sessions/*/*/*/*-$thread.jsonl"
$logs = @(Get-ChildItem -Path $pattern -File)
if ($logs.Count -ne 1) { throw 'Need exactly one local rollout for the current thread.' }

$used = 0L
$largest = 0L
$stamp = $null
# Codex can append while the shell reads. Leave a partial final record for the next poll.
$stream = [IO.File]::Open($logs[0].FullName, 'Open', 'Read', 'ReadWrite')
$reader = [IO.StreamReader]::new($stream)
try {
    while ($null -ne ($line = $reader.ReadLine())) {
        if (-not $line.Contains('"token_count"')) { continue }
        try { $row = ConvertFrom-Json -InputObject $line -DateKind String } catch {
            if ($reader.EndOfStream) { break }
            throw
        }
        if ($row.type -ne 'event_msg' -or $row.payload.type -ne 'token_count') { continue }
        $info = $row.payload.info
        if ($null -eq $info.total_token_usage.total_tokens) { continue }
        $total = [long]$info.total_token_usage.total_tokens
        if ($total -lt $used) { throw 'Usage counter decreased. Reconcile before work.' }
        if ($total -eq $used) { continue }
        $largest = [Math]::Max($largest, [Math]::Max($total - $used, [long]$info.last_token_usage.total_tokens))
        $used = $total
        $stamp = $row.timestamp
    }
} finally { $reader.Dispose() }

# Heuristic for this retry. Reserve for one unreported call, next work, close and final reply.
$callReserve = [Math]::Max(12000L, 2L * $largest)
$projected = $used + 4L * $callReserve
$action = if ($used -eq 0 -or $used -le $AfterTotal) { 'WAIT' }
          elseif ($projected -ge 200000L) { 'CLOSE' }
          else { 'WORK' }
[pscustomobject]@{
    thread = $thread
    reading_utc = $stamp
    total_tokens = $used
    largest_call_tokens = $largest
    reserved_per_call = $callReserve
    projected_total = $projected
    action = $action
}
