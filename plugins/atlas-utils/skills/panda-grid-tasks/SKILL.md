---
name: panda-grid-tasks
description: Check the status of the user's ATLAS grid (PanDA) tasks from bigpanda, summarise progress, group failed jobs by error, and retry or kill tasks. Use when the user asks about their grid jobs or tasks, prun/pathena/gridsubmit submissions, bigpanda, "are my jobs done", "why did my task fail", or wants to retry or kill grid tasks.
---

# PanDA grid tasks

`scripts/bigpanda.py` (in this skill's base directory) downloads the user's tasks from
bigpanda as JSON and prints, filters and summarises them. It can also group failed jobs
by error and retry or kill tasks through panda-client.

## Setup (every shell)

The script needs panda-client, which provides the OIDC login. That needs a machine with
`/cvmfs` (lxplus or an institute node):

```bash
source /cvmfs/atlas.cern.ch/repo/ATLASLocalRootBase/user/atlasLocalSetup.sh -q
lsetup -q panda
```

Run both lines in the same Bash call as the script, because shell state does not carry over.
Without them the script exits with `panda-client not found`.

Use `python3 <skill-dir>/scripts/bigpanda.py`, where `<skill-dir>` is this skill's base directory.

## First login

bigpanda no longer accepts SSO cookies, so the script uses the same OIDC token as prun and pbook.
The token is kept in `~/.pathena/.token` and refreshed automatically. When no valid token or
refresh token exists, panda-client prints a `https://atlas-auth.cern.ch/device?user_code=...`
URL, then waits for a `[y/n]` answer on stdin.

- Always run the script with `< /dev/null` from Bash. If a login is needed, it then fails at
  once with `EOFError` after printing the URL, instead of hanging.
- When that happens, the user has to log in interactively. Ask them to run the command
  themselves in a terminal, open the URL, sign in with their CERN account, and answer `y`.
  If a tool for typing into the user's terminal is available, start the command there and
  read back the URL. You cannot answer the prompt for them. After that, `< /dev/null` runs work.

## Common commands

| Goal | Command |
|---|---|
| Refresh and show all tasks with a summary | `bigpanda.py -d --stats` |
| Also group failed jobs by error | `bigpanda.py -d --stats --errors` |
| Only some tasks | `-n 'v02&&~data'` (name), `-s running` (status), `-i 12345678` (task id) |
| Use the cached list without downloading | `--db` |
| Older tasks (default is 15 days) | `-d --days 60` |
| Someone else's / other name pattern | `-u NICKNAME` or `-f 'user.nick.MyAna*'` |
| Output dataset names of done tasks (for rucio download) | `--dw` (adds `# (status)` for unfinished ones) |
| Task links | `--links` |
| Hide broken tasks / hide some tasks for good | `--hide-broken` / `--mask` |

Filter syntax for `-n` and `-s`: `a` means contains a, `~a` means does not contain a,
`a&&b` means all terms hold, and `a||b` means any term holds. Don't mix `&&` and `||`.

The default grid username is the CERN username from the login token, so `-u` is rarely needed.
The task list is cached in `~/.jobs.json` and downloaded again when it is older than 15 minutes
or when `-d` is given.

The output has ANSI colours, so pipe it through `sed 's/\x1b\[[0-9;]*m//g'` to strip them. Each
task line shows the task id, task name, status, finished/total files, % done and, if any, the
number of failed files.

## Reporting to the user

- Lead with the headline: how many tasks are done, running or pending, the overall % of files
  finished, and whether anything failed or broke.
- Then group the tasks in a way that fits their names. For example: data by period, MC by DSID
  or physics process, or campaign versions. Use a compact table.
- Point out anything odd: tasks with failed files, `broken` or `failed` tasks, or tasks sitting
  at 0% while marked running.
- Progress counts only finished files, so it can jump suddenly.
- For failures, run with `--errors` (optionally with `-i TASKID`). It prints, for each task, the
  failed jobs grouped by error component and code (`pilot:1305`, `exe:65`, `ddm:...`), with a
  sample message and the most affected sites. Explain what the main error means, and whether a
  retry is likely to help (site, transfer or memory issues) or the payload itself is failing
  (exe errors on every site). Then suggest a next step.

## Retry and kill: always ask first

`--retry` and `--kill` act on **every task matching the filters**, through panda-client.

1. First run the same filters without `--retry`/`--kill`, and show the user exactly which
   tasks would be affected.
2. Go ahead only after the user explicitly says yes for those tasks. Killing cannot be undone.
3. The script asks `[y/N]` itself. Answer that by piping the user's answer
   (`echo y | ... --retry`). Never add `-y` on your own initiative.
4. Report the server answer for each task.
