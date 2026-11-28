# <Project name>

## Context

<One paragraph: physics/analysis goal, target phase space, what is fixed and what is being measured.>

## Documents

- `summary.md`: original proposal; its claims are proposals, not established facts.
- `strategy.md`: objective, measurement definition, phases and open questions.
- `decisions.md`: pending decisions and the dated decision log (D-NNN). Cite IDs.
- `tasks/README.md`: the only status index. `tasks/NNN_*.md`: task specifications.
- `reports/NNN_*.md`: evidence for task NNN. `studies/NNN_*/`: task-local scripts, summaries, `runs.md`.
- `scripts/`, `configs/`: reusable tools and configurations. `comms/`: emails/slides drafts (not evidence).

## Current authorisations (updated <YYYY-MM-DD>, see D-NNN)

- Allowed: <e.g. local tests on the supplied samples; builds; read-only grid/metadata queries>.
- Not allowed without an explicit new instruction: <e.g. grid submission, sending emails, pushing to shared branches>.

## External locations

- Code: <repo URL>, branch `<branch>`; checkout at `<path>` (record the revision in reports; do not copy code here).
- Input data root: `<path>`.
- Intermediate outputs and builds: `~/claude-tmp/<project>/<task>/` (never /tmp or this repository).
- Environment setup: <commands>.

## Rules

- Execute only the task the user requests. Follow the "Mode 2" workflow: runs.md during work; report, task checkboxes, tasks/README row and decisions.md after every working session.
- Keep Observed / Proposed / Assumption visibly separate. Do not silently redefine <measurement definition, denominator, selections ...>.
- Fixed elements (<e.g. trained networks>) stay fixed; report missing inputs instead of inventing values.
- Preserve user work in all checkouts. Use relative paths in shared docs; absolute host paths in run records.
- Report skipped checks and blockers explicitly.
