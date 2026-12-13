"""Render the harness ticket queue as a one-page progress view.

Standard library only. Read-only on the queue.

    python harness_dashboard.py QUEUE.json --out DASHBOARD.html
    python harness_dashboard.py QUEUE.json --text

The integrator runs it at every ticket open and close. The page reloads itself
every 60 seconds, so it can stay open in a browser tab.
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import datetime
from pathlib import Path

CLOSED = ("pass", "fail", "blocked")
ORDER = ("pass", "fail", "blocked", "in_progress", "queued")
LABEL = {
    "pass": "Passed",
    "fail": "Failed",
    "blocked": "Blocked",
    "in_progress": "In progress",
    "queued": "Queued",
}
ICON = {"pass": "✓", "fail": "✕", "blocked": "■", "in_progress": "▶", "queued": "○"}


def load(path: Path) -> dict:
    queue = json.loads(path.read_text(encoding="utf-8"))
    for t in queue.get("tickets", []):
        if t.get("status") not in ORDER:
            raise SystemExit(f"Ticket {t.get('id')}: unknown status {t.get('status')!r}")
    return queue


def owner_usage(queue):
    """Count reservations and measured elapsed time for this cycle's tickets."""
    cycle = queue["cycle"]
    scoped = [t for t in queue["tickets"] if t["id"] in cycle["authorized_tickets"]]
    return dict(jobs=sum(t["used"]["jobs"] for t in scoped),
                owner_seconds=sum(t["used"]["owner_seconds"] for t in scoped),
                pending_seconds=sum(r["reserved_seconds"] for t in scoped
                                    for r in t.get("job_receipts", {}).values() if r["state"] == "pending"))


def summarize(queue: dict) -> dict:
    tickets = queue.get("tickets", [])
    counts = {s: sum(1 for t in tickets if t["status"] == s) for s in ORDER}
    closed = sorted(
        (t for t in tickets if t["status"] in CLOSED),
        key=lambda t: t.get("closed_at") or "",
    )
    agents = [
        dict(a, ticket=t["id"])
        for t in tickets
        if t["status"] == "in_progress"
        for a in t.get("agents", [])
    ]
    cycle = queue.get("cycle", {})
    ceiling = cycle.get("ceiling") or 0
    resources = isinstance(ceiling, dict)
    if resources:
        used = owner_usage(queue)
        cycle_share = max(used[key] / ceiling[key] for key in ("jobs", "owner_seconds"))
        cycle_detail = (f"{used['jobs']} / {ceiling['jobs']} jobs, "
                        f"{used['owner_seconds']:,.2f} / {ceiling['owner_seconds']:,} owner seconds")
    else:
        cycle_share = (cycle.get("used", 0) / ceiling) if ceiling else None
        cycle_detail = (f"{cycle.get('used', 0):,} of {ceiling:,} {cycle.get('unit', '')}"
                        if ceiling else "No ceiling recorded")

    halts = []
    last3 = closed[-3:]
    if len(last3) == 3 and not any(t.get("moved_progress") for t in last3):
        halts.append("Three tickets in a row closed without moving the progress number.")
    if len(closed) >= 2 and all(t["status"] == "fail" for t in closed[-2:]):
        shared = set(closed[-1].get("ledger_rows", [])) & set(closed[-2].get("ledger_rows", []))
        if shared:
            halts.append("Two tickets in a row failed on " + ", ".join(sorted(shared)) + ".")
    if cycle.get("status") == "closed":
        halts.append("This cycle is closed.")
    if resources and cycle_share >= 1:
        halts.append("The pilot has spent its job or owner-second allowance.")
    if cycle.get("gate_exceptions", 0) > 1:
        halts.append("More than one gate exception this cycle.")
    over = [
        t["id"]
        for t in tickets
        if t["status"] == "in_progress" and budget_share(t) is not None and budget_share(t) >= 1
    ]
    if over:
        halts.append("Over budget: " + ", ".join(over) + ".")
    return {
        "total": len(tickets),
        "counts": counts,
        "closed": sum(counts[s] for s in CLOSED),
        "agents": agents,
        "cycle_share": cycle_share,
        "cycle_detail": cycle_detail,
        "halts": halts,
    }


def meter_key(t: dict):
    """Jobs are the primary budget (counted by the launcher); tool calls the fallback."""
    bud = t.get("budget") or {}
    return "jobs" if bud.get("jobs") else "tool_calls" if bud.get("tool_calls") else None


def budget_share(t: dict):
    key = meter_key(t)
    if key is None:
        return None
    used = t.get("used") or {}
    bud = t["budget"]
    shares = [used.get(key, 0) / bud[key]]
    if bud.get("owner_seconds"):
        shares.append(used.get("owner_seconds", 0) / bud["owner_seconds"])
    return max(shares)


def text_view(queue: dict, s: dict) -> str:
    width = 30
    total = s["total"] or 1
    done = round(width * s["closed"] / total)
    p = queue.get("progress", {})
    lines = [
        f"Tickets  [{'#' * done}{'.' * (width - done)}] {s['closed']}/{s['total']} closed",
        "         " + "  ".join(f"{LABEL[k]} {s['counts'][k]}" for k in ORDER),
        f"Agents   {len(s['agents'])} working"
        + ("".join(f"\n         {a['ticket']}  {a.get('role', '?')} ({a.get('model', '?')})" for a in s["agents"])),
        f"Progress since installation: {p.get('ledger_rows_changed', 0)} of {p.get('ledger_rows_total', 0)} ledger rows moved; "
        f"{p.get('km2_production', 0):,.0f} km2 through the production route; "
        f"{p.get('km2_accepted', 0):,.0f} km2 author-accepted",
    ]
    if s["cycle_share"] is not None:
        lines.append(f"Cycle    {s['cycle_detail']} ({s['cycle_share']:.0%})")
    for h in s["halts"]:
        lines.append("HALT     " + h)
    return "\n".join(lines)


CSS = """
:root{--page:#f9f9f9;--surface:#ffffff;--ink:#191919;--ink2:#666666;--grid:#e7e7e7;--axis:#c2c2c2;
--pass:#0aac23;--fail:#dc3c3d;--blocked:#fbb315;--in_progress:#257de0;--queued:#c2c2c2;--track:#efefef}
@media (prefers-color-scheme:dark){:root{--page:#0b0b0b;--surface:#191919;--ink:#efefef;--ink2:#9c9c9c;
--grid:#303030;--axis:#474747;--in_progress:#338ced;--queued:#474747;--track:#303030}}
*{box-sizing:border-box}
body{margin:0;background:var(--page);color:var(--ink);font:14px/1.45 system-ui,Segoe UI,sans-serif}
main{max-width:1100px;margin:0 auto;padding:24px 20px 48px}
h1{font-size:20px;margin:0 0 2px}h2{font-size:15px;margin:28px 0 10px}
.sub{color:var(--ink2);margin:0 0 18px}
.note{border:1px solid var(--axis);border-radius:6px;padding:8px 12px;margin:0 0 14px;background:var(--surface)}
.halt{border-left:4px solid var(--fail)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.tile{background:var(--surface);border:1px solid var(--grid);border-radius:8px;padding:14px 16px}
.tile .k{color:var(--ink2);font-size:12px}.tile .v{font-size:28px;font-weight:600;line-height:1.2}
.tile .d{color:var(--ink2);font-size:12px}
.card{background:var(--surface);border:1px solid var(--grid);border-radius:8px;padding:16px}
.bar{display:flex;gap:2px;height:22px}
.bar span{display:block;min-width:3px;border-radius:4px}
.legend{display:flex;flex-wrap:wrap;gap:16px;margin-top:10px;color:var(--ink2);font-size:13px}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}
table{width:100%;border-collapse:collapse}
th{text-align:left;font-weight:500;color:var(--ink2);font-size:12px;border-bottom:1px solid var(--axis);padding:6px 8px}
td{border-bottom:1px solid var(--grid);padding:8px;vertical-align:top}
td.num{white-space:nowrap}
.id{font-weight:600;white-space:nowrap}.rows{color:var(--ink2);font-size:12px}
.st{white-space:nowrap}.st i{font-style:normal;display:inline-block;width:18px;height:18px;line-height:18px;
text-align:center;border-radius:4px;color:#fff;font-size:11px;margin-right:6px}
.st i.blocked,.st i.queued{color:#0b0b0b}
.meter{height:8px;background:var(--track);border-radius:4px;overflow:hidden;min-width:120px}
.meter b{display:block;height:100%;border-radius:4px;background:var(--in_progress)}
.meter b.hot{background:var(--blocked)}.meter b.over{background:var(--fail)}
.small{color:var(--ink2);font-size:12px}
"""


def esc(x) -> str:
    return html.escape(str(x))


def html_view(queue: dict, s: dict, source: Path) -> str:
    p = queue.get("progress", {})
    total = s["total"] or 1
    out = ["<!doctype html><html lang='en'><head><meta charset='utf-8'>",
           "<meta http-equiv='refresh' content='60'>",
           "<meta name='viewport' content='width=device-width,initial-scale=1'>",
           "<title>Harness progress</title><style>", CSS, "</style></head><body><main>",
           "<h1>Harness progress</h1>",
           f"<p class='sub'>Cycle {esc(queue.get('cycle', {}).get('id', 'not set'))} · rendered "
           f"{datetime.now():%Y-%m-%d %H:%M} from {esc(source.name)}</p>"]
    if queue.get("sample"):
        out.append("<p class='note'>Sample data for layout only. These tickets and numbers are not project state.</p>")
    for h in s["halts"]:
        out.append(f"<p class='note halt'><strong>Halt:</strong> {esc(h)}</p>")

    cyc = "not set" if s["cycle_share"] is None else f"{s['cycle_share']:.0%}"
    cyc_d = esc(s["cycle_detail"])
    tiles = [
        ("Tickets closed", f"{s['closed']} / {s['total']}",
         f"{s['counts']['in_progress']} in progress, {s['counts']['queued']} queued"),
        ("Agents working now", str(len(s["agents"])),
         esc(", ".join(sorted({a.get("role", "?") for a in s["agents"]}))) or "None"),
        ("Ledger rows moved since installation", f"{p.get('ledger_rows_changed', 0)} / {p.get('ledger_rows_total', 0)}",
         f"{p.get('km2_production', 0):,.0f} km² via production route · {p.get('km2_accepted', 0):,.0f} km² accepted"),
        ("Cycle allowance used", cyc, cyc_d),
    ]
    out.append("<div class='tiles'>")
    for k, v, d in tiles:
        out.append(f"<div class='tile'><div class='k'>{esc(k)}</div><div class='v'>{esc(v)}</div><div class='d'>{d}</div></div>")
    out.append("</div>")

    out.append("<h2>Tickets by status</h2><div class='card'><div class='bar' role='img' aria-label='"
               + esc(", ".join(f"{LABEL[k]} {s['counts'][k]}" for k in ORDER)) + "'>")
    for k in ORDER:
        n = s["counts"][k]
        if n:
            out.append(f"<span style='flex:{n};background:var(--{k})' title='{LABEL[k]}: {n} of {s['total']}'></span>")
    out.append("</div><div class='legend'>")
    for k in ORDER:
        out.append(f"<span><span class='sw' style='background:var(--{k})'></span>{LABEL[k]} {s['counts'][k]}"
                   f" ({s['counts'][k] / total:.0%})</span>")
    out.append("</div></div>")

    out.append("<h2>Tickets</h2><div class='card'><table><thead><tr><th>Ticket</th><th>Status</th>"
               "<th>Budget used</th><th>Fixes</th><th>Agents</th></tr></thead><tbody>")
    rank = {k: i for i, k in enumerate(("in_progress", "queued", "blocked", "fail", "pass"))}
    for t in sorted(queue.get("tickets", []), key=lambda t: rank[t["status"]]):
        st = t["status"]
        used = (t.get("used") or {})
        bud = (t.get("budget") or {})
        share = budget_share(t)
        if share is None:
            meter = "<span class='small'>No limit set</span>"
        else:
            cls = "over" if share >= 1 else "hot" if share >= 0.8 else ""
            key = meter_key(t)
            unit = "jobs" if key == "jobs" else "tool calls"
            note = f"{used.get(key, 0)} / {bud[key]} {unit}"
            if bud.get("owner_seconds"):
                note += f" · {used.get('owner_seconds', 0):,.0f} / {bud['owner_seconds']:,} s"
            meter = (f"<div class='meter' title='{esc(note)}'>"
                     f"<b class='{cls}' style='width:{min(share, 1):.0%}'></b></div>"
                     f"<div class='small'>{note}</div>")
        agents = "<br>".join(f"{esc(a.get('role', '?'))} <span class='small'>{esc(a.get('model', ''))}</span>"
                             for a in t.get("agents", [])) or "<span class='small'>None</span>"
        out.append(
            f"<tr><td><span class='id'>{esc(t['id'])}</span> {esc(t.get('title', ''))}"
            f"<div class='rows'>{esc(', '.join(t.get('ledger_rows', [])))} · {esc(t.get('type', ''))}</div></td>"
            f"<td class='st'><i class='{st}' style='background:var(--{st})'>{ICON[st]}</i>{LABEL[st]}</td>"
            f"<td>{meter}</td>"
            f"<td class='num'>{used.get('fix_attempts', 0)} / {bud.get('fix_attempts', 2)}</td>"
            f"<td>{agents}</td></tr>")
    out.append("</tbody></table></div></main></body></html>")
    return "".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("queue", type=Path)
    ap.add_argument("--out", type=Path, help="write the HTML page here")
    ap.add_argument("--text", action="store_true", help="print a terminal summary")
    a = ap.parse_args(argv)
    queue = load(a.queue)
    s = summarize(queue)
    if a.out:
        a.out.write_text(html_view(queue, s, a.queue), encoding="utf-8")
    if a.text or not a.out:
        print(text_view(queue, s))
    return 0


if __name__ == "__main__":
    sys.exit(main())
