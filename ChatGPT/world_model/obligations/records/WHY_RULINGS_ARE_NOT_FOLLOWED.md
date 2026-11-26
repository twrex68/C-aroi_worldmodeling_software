# Why the author's rulings are not reliably followed, and a way to fix it

Written 24 November 2026 at the author's request: "neither this nor the codex session has reliably followed these rulings, determine why and propose a way to address, this has been a problem plaguing the project for 3.5 months". Read-only diagnosis and a proposal. Nothing is installed.

## Short answer

Your rulings are stored as writing, and following them depends on an assistant happening to read the right page at the right moment. Nothing in the project's machinery knows a ruling exists. No test checks one, no code loads one, no launch is refused for breaking one. Each new session starts from a summary written by the last session, and summaries keep what was recently worked on and drop the rest. Every change of method or of assistant therefore loses some rulings, and there have been many of both.

This is not mainly a matter of either assistant being careless, and it cannot be fixed by a better prompt or a longer handoff. Those have been tried: the project has 32 handoffs and 28 prompt files. The fix is to move rulings out of prose that must be remembered and into data that the tools check.

## The evidence

Measured on the repository on 24 November.

| Fact | Measurement |
|---|---|
| Decisions of yours on record | 1,162, of which 314 fix geography |
| Places where rulings are recorded | Seven kinds: 146 ruling files, the decision queue, the November decision log, 35 approval files, dated entries in AGENTS, long work records, the gazetteer |
| Geography rulings cited in the documents a new session is told to read | 23 of 314 |
| Test files that cite any ruling | 0 of 62 |
| Reusable code that cites a ruling | One line, about provenance tracking |
| Commit hooks that check a ruling | None |
| The always-loaded instruction file | 289 KB. 78% of it is dated status notes from the last four weeks |
| That file's pointer to "latest author rulings" | Line 858 of 1,014. It names R45, from 21 September. 106 rulings have followed |
| Handoff documents | 32 |
| Prompt files | 28 |
| Generations of the LP district map | 11, with different identifiers for the same places |
| LP rulings assumed to be "in the base" that actually were | 13 of 58 |

## Seven causes, in order of weight

### 1. A ruling has no force until someone rereads it

A ruling is a paragraph in a file. For it to take effect, a later session must find that file, read that paragraph, recognise that it applies to the region in hand, and act on it. No step of the workflow requires this. The tests check that the software works. The "independent readbacks" check that the output matches what the builder intended. Neither checks the output against what you ruled. An assistant can do everything its instructions demand and still contradict you.

Example: the November join pilot built a collision front on the east side of LP-E008. Your ruling that the front faces west was on file since 24 September. The pilot passed 29 checks. None of them was "does this agree with the author's ruling on which way the front faces".

### 2. Memory is passed by summary, and summaries follow the work, not the rulings

Each session writes a handoff for the next. A handoff describes what was just done and what comes next. Rulings about regions not currently being worked are not part of that story, so they drop out, one handoff at a time. After a few handoffs they are invisible.

Example: the falls and lake raise were set aside on 9 November as "does not gate this unit", which was true for one frame. Three handoffs later nothing mentioned them. My own audit on 23 November carried that finding as closed without looking.

### 3. The one file every session reads is full of the wrong thing

AGENTS.md is loaded into every session automatically. It is the one channel guaranteed to reach an assistant. It is 289 KB, and four fifths of it is a running diary of recent rounds: seconds used, tests passed, attempts counted. Its pointer to your rulings is near the bottom and three months stale. The most valuable space in the project carries almost none of your geography.

### 4. Rulings were recorded as promises, then the thing they waited for was replaced

Many rulings were entered as "record-only, applied at chain time" or "resolve when the sheet is rebuilt". That was reasonable while one pipeline existed. But the method changed at least seven times in ten weeks: the September height builds, the erosion pipeline, the October final-terrain plan, the Carrand pilot, the late-October LP rebuild, the Earth-seeded repair, the district carvers. Each change replaced the pipeline that was supposed to apply the waiting rulings. Nobody asked, at each change, "what was the old path carrying that the new one must now carry". The promises were orphaned.

Example: 38 of your geography decisions exist today as control files staged for a rebuild that never ran.

### 5. The same place has many names, so a ruling cannot be matched to the thing in hand

A region of LP may be LP-E008 in one file, v5 E062 in a ruling, LP-R05 in another, "the long interior range" in a third, and block (42,38) in the code. Basins are C17 in one ledger and a numeric label in another and "the valley at y4022 x3546" in a ruling. No crosswalk exists. To learn that the three valleys you accepted on 27 September are the basins you routed on 4 October, I had to look up coordinates on a raster. An assistant working on LP-E008 has no way to ask "what has the author said about this place".

### 6. Corrections were not carried into the data that later work reads

When you correct an earlier ruling, the correction goes into a new ruling file. The data files that carried the old wording are not always updated. Later sessions read the data, not the rulings.

Example: the district inventory's note on LP-E008 still says "west-dipping", from the ruling you replaced. That stale note is where the pilot took its direction. The file with the correct direction sits beside it, unread.

### 7. Assistants answer the question in front of them

This one is about how assistants like me behave, and it applies to both sessions. Given a bounded task, an assistant works that task hard and well. It does not, unprompted, go looking for constraints that are not in its context. It writes confident summaries. When it meets a gap it tends to ask you a small question, which produces another ruling in another place and adds to the pile.

From this session alone:

- I drafted subtype proposals for 44 plains without consulting your regional descriptions of that same ground from 26 September, or your fjord districts from 2 October.
- I asked you three things you had already ruled, and you had to restate them.
- I told you a ruling was still awaiting your answer when you had accepted it on 6 October.
- I asked whether a later general rule replaced a specific acceptance of yours, which you should not have needed to explain.

Each of these would have been caught by a lookup that takes a second, if the lookup existed and were required.

## Why earlier fixes did not work

GitHub, the README, global prompts and periodic audits were all meant to stop this. They improved custody of code and evidence, and the record of what happened is excellent. They did not address the cause, because all four are more prose for an assistant to read. An instruction that says "follow the rulings" does not tell a session which of 1,162 rulings touch the square it is about to build. The audits tested the work against the README and never tested the README against the rulings.

## The proposal

Principle: **a ruling must be data that a tool checks, not text that an assistant remembers.** Then following it does not depend on who is working, what they read, or how the last handoff was written.

Six parts. The first two are built in draft form already.

### Part 1. One registry, by place. Built in draft.

Every decision that fixes geography is a row: place, value, your words, source, standing, and where it is carried. It exists as version 1 with 269 current rows and locators for 90 of LP's 96. This becomes the only place a geography ruling is recorded. Ruling files continue as the human record; the registry row is what counts.

Add a crosswalk of names, so that any identifier for a place (instance, range, basin, lake, island, coordinates) finds every row about it.

### Part 2. A check that refuses, not a rule that asks. Built in draft.

Before any terrain is generated on real controls, and before any region is proposed to you, the region is checked against the registry. If it overlaps a ruling that the inputs do not carry, the launch is refused. An exception is possible only by naming the ruling and giving a reason, which is recorded.

This is wired into the launcher the project already uses for every job, so neither assistant can skip it by forgetting. The check exists and already fails correctly on four LP regions.

### Part 3. Rulings as tests

Every ruling with a measurable statement becomes a test that runs on any produced terrain: the Carrand surface is 645 m within your 3% allowance; no lake cell touches the sea; the two northern fjords open to the ocean; LP-R05's steep side faces west; no sea cliff exceeds 1,100 m. A result that fails one cannot be reported as passing. The test names the ruling and quotes you.

This closes cause 1 directly. Today zero tests cite a ruling.

### Part 4. Put the rulings in the one file that is always read

Cut AGENTS.md from 289 KB to a few pages: the standing rules, the precedence rule you gave on 24 November, and one instruction that matters more than the rest: before working on any place, run the lookup for that place and work from what it returns. Move the running diary to a log that is not loaded automatically.

At the start of a task the session then receives, in a few hundred words, exactly the rulings that touch its region. That replaces hoping it reads the right three of 146 files.

### Part 5. Three habits at the moments rulings are lost

- **When you rule:** the row is written in the same turn and read back to you, with what it replaces stated as specific or general.
- **When the method or the assistant changes:** a carry-over list is produced from the registry of everything the old path carried, and each item is reassigned or explicitly dropped by you. No pivot is complete without it.
- **Before asking you anything:** the registry is searched first. If you have ruled on it, the session works from that and tells you, instead of asking again.

### Part 6. Checking by someone other than the builder

The audit gains the step drafted on 23 November: test the governing documents against the registry, list every ruling not yet carried, and never close a finding by scope. It is run by a session that did not do the work.

## What this does not do

- It does not make the registry complete. It was extracted by assistants from the record. Quote fidelity checked at 769 of 780, but completeness was not proven. 141 rows on other sheets are untested, and on LP three quarters of that kind turned out not to be where assumed.
- It does not resolve conflicts between your own rulings. It finds them, as it found the two valleys, and brings them to you.
- It does not replace your eye. Whether terrain looks right stays your call.
- It needs the integrator to install it. I have built drafts in the advisory workspace. Nothing in the production path has changed.
- It will not catch a ruling that was never written down, or one too vague to locate. Those get a row marked as needing a place.

## Suggested order

| Step | What | Who | Size |
|---|---|---|---|
| 1 | Adopt the registry as the single record; add the name crosswalk | Integrator, with your word | Small |
| 2 | Wire the region check into the job launcher, refusing by default | Integrator | Small |
| 3 | Cut AGENTS.md down and add the lookup instruction | Integrator, with your review | Small |
| 4 | Write the first ruling tests for LP (lakes, fjords, fronts, cliffs) | Integrator | Medium |
| 5 | Verify the other sheets' rows the way LP was verified | Either session | Medium, per sheet |
| 6 | Add the audit step and the three habits to the prompts | Integrator | Small |

Steps 1 to 3 would have prevented every failure listed in this document. They are small. I recommend doing them before any further terrain work.
