---
name: research-project-workflow
description: Set up and run a research/analysis project as a strategy plus numbered tasks, reports, studies and a decision log, with evidence-first reporting and explicit execution boundaries. Use when starting a new physics/data-analysis project ("start a new project", "set up tasks/reports/studies"), when writing or executing a numbered task (tasks/NNN_*.md), writing its report, recording a user decision, or tidying status across these files.
---

# Research project workflow

A project is driven by a small set of plain-Markdown documents that a human and any
agent (Claude, Codex, ...) can pick up cold. The structure separates **what we plan**
(strategy, task specs), **what was decided** (decision log), **what was done and
observed** (reports, studies), and **what the agent may do** (AGENTS.md).

Templates are in `templates/` next to this file. Copy and fill them; delete sections
that do not apply rather than leaving boilerplate.

## Layout

```
AGENTS.md            rules for agents: context, conventions, authorisations, external paths
CLAUDE.md            one line: "@AGENTS.md" (so Claude Code and Codex read the same rules)
summary.md           original proposal / background, kept as written (not a fact source)
strategy.md          objective, measurement definition, phases, main open questions
decisions.md         pending decisions on top, dated decision log (D-NNN) below
tasks/README.md      THE status index: one row per task, status, depends-on, report link
tasks/NNN_<slug>.md  task specification (work to be done)
reports/NNN_<slug>.md          main report for task NNN (evidence)
reports/NNN_<topic>.md         optional side notes for task NNN, linked from the main report
reports/figures/NNN_*.png      small selected figures only
studies/NNN_<slug>/  task-local scripts, small JSON/CSV summaries, README.md + runs.md
scripts/             tools reused by more than one task (promoted from studies/)
configs/             configurations, prefixed NNN_ by the task that introduced them
comms/               drafts for people: emails, slides, meeting notes (not evidence)
codes/ (optional)    checkouts of external code; never duplicated, revision recorded
```

Bulk data, ROOT/parquet outputs, builds and credentials stay **outside** the project,
under the external roots named in AGENTS.md. Reports record their paths.

## Mode 1: starting a new project

1. Ask the user (one round, only what you cannot infer): one-paragraph objective,
   agreed scope/constraints, external code repositories and branches, execution host,
   where bulk data and intermediate outputs go, and what execution is authorised now
   (e.g. "local tests only, no grid submission").
2. Create the layout above from `templates/`. Fill `AGENTS.md` and `strategy.md` from
   the answers and any existing proposal (put a supplied proposal in `summary.md`
   unchanged and mark claims there as proposals). Leave unknowns as explicit
   "Open question" items, never invented values.
3. Write tasks only for the first phase in detail (normally a review/feasibility task
   001). Later phases get one row each in `tasks/README.md` with status `planned`;
   write their spec files when their prerequisites are near, so they reflect what
   earlier tasks found instead of guesses.
4. `git init` if the directory is not a working repository (check `git status`
   actually works: an empty `.git/` is not a repository). Copy `templates/gitignore`
   to `.gitignore` (data, builds, `codes/`). Commit the scaffold.

## Mode 2: executing task NNN

Before work: read `AGENTS.md`, `decisions.md`, `tasks/README.md`, the task spec,
reports of the tasks it depends on, then the relevant part of `strategy.md`. Check the
external code checkout's status and preserve existing changes.

During work:
- Record every run in `studies/NNN_<slug>/runs.md` as you go (template there):
  date, code revision + dirty state, config, exact command, input identifiers,
  output location, event counts / exit status. Write it at run time, not at the end.
- Keep outputs in the external output root (e.g. `~/claude-tmp/<project>/NNN/<run>`),
  never in `/tmp`.
- If the user gives a new requirement or physics choice, add it to `decisions.md`
  first, then reference its ID (D-NNN) in the task and report.
- If new work has its own deliverable, propose a new task instead of growing the
  current spec. Small clarifications go in the spec's dated "Amendments" section.

After work (every session that changed something, not only at completion):
1. Report: update the "Current status" block at the top, append a dated section with
   what was done, observed results, and checks skipped. If a new result contradicts an
   earlier statement in the report, edit the earlier statement to point at the new
   one ("Superseded 2026-11-27 by §10") so the report never contradicts itself.
2. Task spec: tick checkboxes only with evidence in the report; partial items stay
   unticked with a one-line note.
3. `tasks/README.md`: update the task's row (status, date, next gate). This is the
   only place where status of all tasks is tabulated; `strategy.md` links to it.
4. `decisions.md`: move resolved questions to the log; add new open questions.
5. Commit the project with a message naming the task.
6. Tell the user: what changed, what is now known, what blocks the next step.

## Conventions

**Evidence labels.** In reports, keep three kinds of statement visibly apart:
*Observed* (measured/checked, with source: file, command, revision), *Proposed*
(a choice awaiting a decision), *Assumption* (untested, used anyway; say what would
test it). Never present a proposal from summary.md or from a person as established.

**Scope stated once.** Each report's status block states the scope of its evidence
once (sample, statistics, what it is *not*, e.g. "unweighted local counts, not
efficiencies"). Do not repeat caveats in every paragraph; repeat only where a number
could be misread out of context.

**Status vocabulary** (tasks/README.md, task and report headers):
`planned` (row only) · `specified` · `in progress` · `blocked: <what>` ·
`done` · `done with limitations: <what>` · `superseded by NNN`.
A task is done when its acceptance criteria are met, not when its code exists.

**Authorisations live in AGENTS.md.** The current execution boundary ("local only",
"no grid submission", "no emails sent on the user's behalf") is stated once there
with its date. Task specs say only what is specific to them. Change it only on an
explicit user instruction, and log that as a decision.

**Decisions.** User clarifications and meeting outcomes become entries
`D-NNN (date): decision. Source. Affects: tasks. Supersedes: D-MMM.` Specs and
reports cite D-NNN instead of "the 9 November clarification".

**Do not silently redefine** the measurement definition, denominators, selections
or other agreed physics choices; propose the change and log it when accepted.

**Corrections.** When a recorded fact is wrong, correct it in place and keep a short
trace: "(corrected 2026-11-28; first recorded as X)".

**Scripts.** A script starts in `studies/NNN_<slug>/`. Promote it to `scripts/` when a
second task needs it, keeping a stub or note in the original place. Every study
directory has a README listing its scripts, how to run them, and which outputs are
derived from which inputs.

**Side documents.** Decision notes and focused sub-studies for task NNN are
`reports/NNN_<topic>.md`, listed in the main report's "Related notes" section.
Emails, slides and meeting notes go to `comms/` (they are not evidence; facts in them
must also be in a report).

**Figures and data in the repo.** Only small selected figures and summaries (JSON/CSV
of a few kB). Anything regenerable from external data is referenced by path.

## Tidying an existing project

When asked to review or tidy such a project, check for and fix (with the user's OK):
- status tables that disagree (tasks/README vs strategy vs report headers vs specs);
- report headers or summaries contradicted by later sections;
- user decisions recorded only inside task or report prose (move to decisions.md);
- task specs that grew by repeated "added on <date>" blocks (split into new tasks);
- boilerplate repeated across task specs (move to AGENTS.md);
- runs without a recorded command, revision or output path;
- a project directory that is not actually under version control.
