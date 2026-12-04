# Read the LP-T001 release and this chat's cumulative usage before a batch.
[CmdletBinding()]
param([long]$AfterTotal = 0)
$ErrorActionPreference = 'Stop'
$thread = $env:CODEX_THREAD_ID
$queue = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot '../QUEUE.json') | ConvertFrom-Json -DateKind String
$cycle = $queue.cycle
$ticket = @($queue.tickets | Where-Object id -eq 'LP-T001')
if ($ticket.Count -ne 1 -or $ticket[0].status -ne 'in_progress' -or $cycle.status -eq 'closed' -or
    @($cycle.authorized_tickets).Count -ne 1 -or $cycle.authorized_tickets -notcontains 'LP-T001') {
    [pscustomobject]@{ action = 'CLOSE'; reason = 'No open LP-T001 release'; cycle_used = $cycle.used }
    return
}
if ($cycle.session_id -ne $thread) { throw 'The open release belongs to another chat.' }
$baseline = $cycle.baseline.total_tokens
if ($null -eq $baseline) { $baseline = $cycle.baseline.usage.total_tokens }
if ($null -eq $baseline -or $baseline -lt 0 -or $cycle.ceiling -le 0 -or $cycle.unit -ne 'reported tokens') {
    throw 'The open release must identify its token baseline and ceiling.'
}
$ceiling = [long]$cycle.ceiling
$halt = [Math]::Ceiling(0.8 * $ceiling)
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
        if ($total -gt $baseline) {
            $increase = $total - [Math]::Max($used, [long]$baseline)
            $largest = [Math]::Max($largest, [Math]::Max($increase, [long]$info.last_token_usage.total_tokens))
        }
        $used = $total
        $stamp = $row.timestamp
    }
} finally { $reader.Dispose() }

# The local worker adds no model calls. Forecast one unreported call and two closing calls.
$cycleUsed = $used - [long]$baseline
$callReserve = [Math]::Max(12000L, [long][Math]::Ceiling(1.5 * $largest))
$projected = $cycleUsed + 3L * $callReserve
$action = if ($cycleUsed -ge $halt -or $cycle.used -ge $halt) { 'CLOSE' }
          elseif ($cycleUsed -le 0 -or $cycleUsed -lt $cycle.used -or $used -le $AfterTotal) { 'WAIT' }
          elseif ($cycleUsed + $callReserve -ge $halt -or $projected -ge $ceiling) { 'CLOSE' }
          else { 'WORK' }
[pscustomobject]@{
    thread = $thread
    reading_utc = $stamp
    total_tokens = $used
    cycle_used = $cycleUsed
    ceiling = $ceiling
    halt_at = $halt
    largest_call_tokens = $largest
    reserved_per_call = $callReserve
    projected_total = $projected
    action = $action
}
