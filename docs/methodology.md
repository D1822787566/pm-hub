# PM-as-Hub: Orchestrated Feature Development Around a Living Blueprint

## The gap pm-hub fills

AI coding agents have no shortage of skills for individual tasks - brainstorming, planning, test-driven development, code review. What's missing is **orchestration**: a state machine that decides which skills to run, in what order, at what depth, and that ties every action back to a living product blueprint.

Two failure modes dominate without orchestration:

1. **Uniform process for non-uniform work.** A typo fix and a cross-module refactor walk the same 7-phase pipeline. Either the typo drowns in ceremony, or the refactor skips steps it shouldn't.
2. **Disconnected artifacts.** Specs get written, code gets shipped, bugs get fixed - and the original "why" disappears. Six months later, you can't tell which requirement a feature served or which bug relates to which capability.

pm-hub fills both gaps with one thesis: **requirements, features, and bugs are three different granularities of work, tracked separately but connected bidirectionally through a single source of truth.**

## The thesis: three granularities, one blueprint

| Granularity | Skill | Lives in | Lifetime | Tracked as |
|---|---|---|---|---|
| **Requirement** (REQ) | `/pm` | `PM.md` | weeks-months | coarse capability, progress emoji chain |
| **Feature** | `/feature` | `features/<date>-<name>/` | days | spec + acceptance criteria + QA report |
| **Exception** | `/dealEx` | `exception_deal/<date>_<name>.md` | hours-days | root cause + fix + verification |

Relationships:

- One REQ is fulfilled by **multiple features** (usual case)
- One feature can belong to **multiple REQs** (rare, true cross-cutting work)
- One exception attaches to **one REQ** (the capability it broke or affects)

Every feature and every exception **writes back** to its parent REQ. The blueprint stays live.

```
        PM.md (the hub)
   ┌──────────────────────┐
   │ L1  positioning      │
   │ L2  user stories     │
   │ L3  REQs             │
   └────┬────────────┬────┘
        │            │
   write-back    write-back
        ▼            ▼
   features/    exception_deal/
```

## The three skills

### `/pm` - the hub keeper

Maintains `PM.md`, a three-layer blueprint:

- **L1 - Positioning**: what this project is, who it serves, North Star, what it doesn't do. Quarterly stability.
- **L2 - User stories**: "As a <user>, I want <X>, so that <Y>." Each story groups a set of modules. Medium stability.
- **L3 - Requirements**: REQ-XXX entries with description, progress timeline, and links to fulfilling features, related exceptions, and references. Most volatile.

The skill runs as a **grill-me conversation**, not a form. When you say "I want to add offline cache for mobile," it doesn't hand you a template - it asks: "Is this an extension of US-3 (mobile experience) or a new direction? What do you do today without it? What's the cost of not building it?" Three to five rounds of interrogation converge on a one-line description, a parent user story, and an initial progress state.

Critical discipline: `/pm` only manages **what** and **why**. The moment it touches **how**, that's `/feature`'s job.

### `/feature` - complexity-tiered delivery

A 5-phase pipeline (brainstorm -> spec -> review -> implement -> QA -> merge) where **dispatch depth scales with complexity**:

| Tier | Signals | Dispatches | Phase 0.5 visual | Phase 1+2 |
|---|---|---|---|---|
| **T1** | 1 file / <50 lines / no architecture change | ~3 | skip or single | merged (spec writer self-reviews) |
| **T2** | 2-5 files / single module / API change | ~5 | parallel design skills | merged |
| **T3** | cross-module / architecture change / >5 files | ~7+ | serial design skills | split (separate reviewer) |

The orchestrator rule that makes this work: **the main agent is a dispatcher, not an executor.** It never writes code, never runs QA itself. It spawns subagents, waits, relays, and commits. This is what prevents the "agent does everything itself and skips the process" failure mode.

Every feature starts in Phase 0 by locating its parent REQ in `PM.md` (or creating one if it's genuinely new), and ends in Phase 5 by writing the feature folder path back to that REQ's feature list.

### `/dealEx` - dynamic exception flow

The exception pipeline (record -> reproduce -> root-cause -> fix -> verify -> commit) has a twist that distinguishes it from feature-dev: **complexity is judged dynamically, after root-cause analysis, not upfront.**

This is deliberate. For a bug, you can't know the size until you've found the cause. "Dashboard shows 500" might be a missing env var (L1, 1-line fix) or a Python 3.14 + Windows service refactor (L3, multi-file architecture change). The root-cause agent returns with complexity hints; the main agent then judges L1/L2/L3 and trims the rest of the flow accordingly.

| Tier | Reproduce | Root-cause | Fix | Verify | Rollback |
|---|---|---|---|---|---|
| **L1** | maybe skip | yes | skip (main writes fix) | skip (main self-checks) | upgrade to L2 |
| **L2** | maybe skip | yes | yes | yes (basic) | upgrade to L3 |
| **L3** | yes | yes | yes (detailed + risks) | yes (full + side-effects) | max 2 rollbacks |

The **promotion mechanism** is the second key idea: when verification fails, the bug escalates L1 -> L2 -> L3, but **prior findings are preserved**. The root-cause analysis and reproduction evidence are not discarded; the upgraded agent continues from them. Code is rolled back (`git checkout -- .`), but the document lives on.

## Why complexity tiering is the core differentiator

spec-kit, superpowers, and most agent frameworks treat process depth as fixed. pm-hub treats it as a function of task size. The same pipeline runs for a typo and a refactor - but the typo runs it in ~3 dispatches and the refactor in ~7+.

This is not "skip steps for small tasks." Every phase still executes. What changes is:

- Whether phases are merged into one dispatch (T1/T2 spec + review) or split (T3)
- Whether subagents are spawned or the main agent handles it inline (L1 fix + verify)
- Whether design skills run in parallel (T1/T2) or serial (T3) for deeper iteration

The result: small work stays cheap, big work stays rigorous. No ceremony tax on typos, no skipped reviews on refactors.

## Why dynamic complexity (for bugs) matters

Feature complexity can be judged upfront from the request (you know "add dark mode" is bigger than "fix this typo"). Bug complexity cannot - the same symptom can hide a 1-line fix or a multi-day refactor.

Static bug triage forces a guess: file the bug as "small" and discover mid-fix it's actually deep, or file everything as "large" and drown simple fixes in process. pm-hub's dynamic judgment defers the call until after root-cause, when the answer is knowable.

## What pm-hub is NOT

- **Not a PM SaaS.** It doesn't replace Jira or Linear. It's a blueprint + workflow that lives in your repo.
- **Not a CI/CD system.** It orchestrates Claude Code subagents, not your build pipeline.
- **Not opinionated about stack.** Vue, React, Python, Go - all work. pm-hub cares about *flow*, not *framework*.
- **Not a single-skill toolbox.** It's three skills plus a contract between them. The value is the loop, not any individual skill.

## When to use pm-hub

- Solo developer or small team using Claude Code
- Spec-driven development (you write what you want before you build it)
- You want a living blueprint that tracks why each feature exists
- You're tired of bugs and features disconnected from product intent

## When NOT to use pm-hub

- Large team with an existing PM system (Jira/Linear) - the blueprint would duplicate
- Pure scripting or one-off tasks - no product intent to track
- No Claude Code - pm-hub is built on Claude Code's subagent dispatch

## The contract that holds it together

The three skills are independent files. What makes them pm-hub is the **write-back contract**:

1. `/feature` Phase 0 reads `PM.md` to locate the parent REQ
2. `/feature` Phase 5 writes the feature path back to that REQ's feature list
3. `/dealEx` writes the exception path back to its REQ's exception list
4. Both call `generate-kanban` to refresh the visualization

Break the contract and you have three separate skills. Honor it and you have a living blueprint.
