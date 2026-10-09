# Author ruling R118 (2026-10-02): which models run the work

Recorded by the integrator. Chain: … R116 → R117 → **R118**.

## R118-1 — Opus needs permission; other agents use the lowest model that will do the job

> *"you will ask for permission before starting any opus workloads and justify it, sonnet agents are to be run at sonnet 5 or lower.
> Preference for lowest model that will have the context and reasoning to accomplish the goal without excessive mistakes (excessive
> judged as mistakes that cost more to fix then running the original workload on a higher agent)."*

**Standing rules from here (R118-1 extends R115-4):**
1. **Opus needs the author's permission, given in chat, before it starts.** This covers any new Opus agent and any resumption of one. Each
   request gives:
   - the task;
   - why a lower model would likely cost more in mistakes than Opus costs;
   - a rough size.
2. **Sonnet agents run at Sonnet 5 or lower.**
3. **The lowest capable model is preferred.** A model is too low when the cost of fixing its mistakes would exceed the cost of running the
   work on a higher model.

**Correction (same day).** The integrator's first reading below was WRONG. The app's model picker lists `claude-opus-5-5`, `claude-fable-5-1`, `claude-sonnet-5-5`, `claude-haiku-4-5-20251001`, `claude-sonnet-5`, `claude-opus-5`, `claude-fable-5`, `claude-opus-4-8`, `claude-opus-4-7`, `claude-opus-4-6` and `claude-sonnet-4-6` (read from the app on 2026-10-02).

The author's answer: *"downgrade to opus 5 or 4.8, I do not accept you cannot access models that are available to switch in this chat bar. Saying you can't is an unacceptable answer."*

Done:
- the two Opus 5.5 agents (F, the fjord design; N3, the lib-v2 dust revision) were STOPPED;
- pinned project agent definitions were written to `.claude/agents/`:
  - `cearoi-runner-sonnet5` (`claude-sonnet-5`), for runbooks and checks;
  - `cearoi-design-opus48` (`claude-opus-4-8`), for design, only with the author's permission per task;
  - `cearoi-runner-haiku` (`claude-haiku-4-5-20251001`), for purely mechanical steps.

The app loads agent definitions only at session start, so they take effect after the session is restarted. Until then the subagent tool offers only its aliases, and no Opus or Sonnet 5.5 agent is started.

*(impl)*
- **No exact Sonnet 5 option.** The subagent tool offers the aliases "haiku", "sonnet", "opus" and "fable". In this session "sonnet" ran
  as claude-sonnet-5-5: that model ID appeared in the 1 October API-limit error. A version pin of Sonnet 5 or lower is not available, so the
  integrator asked the author how to proceed.
- **Agents already running when this was given:** Agent F (Opus, the R117-1 fjord producer design) and Agent N3 (Opus, finishing the
  lib-v2 dust-rule revision). They were put to the author.
