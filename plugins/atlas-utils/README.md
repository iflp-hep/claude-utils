# atlas-utils

Shared ATLAS tools and instructions for Claude Code. It is meant to grow; for now it covers
the grid workflow. It replaces `panda-grid-tasks` (whose skill it includes unchanged) and adds
shared instructions for the rest of that workflow: Rucio, AMI, downloads and stuck tasks.

Ask Claude things like "check my grid jobs", "why did task 12345678 fail?", "how big are the
v02 ntuples and where are they?", "give me the download list for the done tasks" or
"why is this task still pending?".

## What's inside

| Piece | What it does |
|---|---|
| `skills/panda-grid-tasks` | Task status, progress, failed jobs grouped by error, retry/kill (always asks first). Uses `scripts/bigpanda.py`, which needs only panda-client. |
| `skills/grid-workflow` | Which tool to use at each step: proxy check, `bigpanda.py --dw` for output names (`<taskname>_<STREAM>`, e.g. `_TREE`), the `rucio-atlas` MCP for sizes/files/replicas (not the rucio CLI), the `ami` MCP for metadata and cross-sections, `rucio download`, and reading the JEDI log of tasks stuck in `pending` ("brokerage failed"). |
| `.mcp.json` | Registers the `rucio-atlas` and `ami` MCP servers (stdio commands `rucio-mcp-atlas` and `ami-mcp-atlas`). |

## Requirements

- A machine with `/cvmfs` (lxplus or an institute node). The skills run `setupATLAS` and
  `lsetup panda` themselves.
- A CERN account in the ATLAS VO and a grid certificate.
- A VOMS proxy for Rucio and AMI (not needed for bigpanda):

  ```bash
  setupATLAS
  voms-proxy-init -voms atlas -valid 96:00
  ```

  Claude can't type your certificate passphrase, so it will ask you to run this.
  Before the first Rucio/AMI call, Claude checks it with the `rucio_voms_proxy_info` MCP tool
  and asks you to renew if it has expired. A "Cannot connect to the Rucio server" error from
  the MCP almost always means an expired proxy.
- For the MCP servers: the commands `rucio-mcp-atlas` and `ami-mcp-atlas` on your `PATH`.
  On our analysis nodes they are installed in `/usr/local/bin` by Ansible (`deploy_mcp.yml`).
  They read your proxy from `X509_USER_PROXY` (default `/tmp/x509up_u<uid>`). If your Rucio
  account differs from your username, set `RUCIO_ACCOUNT` before starting Claude. The Rucio
  server is deployed read-only.

### MCP servers: notes

- **Already configured them yourself?** If `claude mcp list` shows `rucio-atlas` / `ami` from
  your user config (`~/.claude.json`) as well as from this plugin, remove your own copy so the
  tools aren't loaded twice:

  ```bash
  claude mcp remove rucio-atlas -s user
  claude mcp remove ami -s user
  ```

- **lxplus or machines without these commands:** the two servers fail to start and show as
  failed in `/mcp`. The skills still work; Claude will not have Rucio/AMI tools
  there. Ask the maintainer of the MCP servers for a setup on that machine if you need them.

## First use of bigpanda

bigpanda needs an OIDC token instead of an SSO cookie, so the plugin uses the same login as
`prun`/`pbook`. The first time, the script prints a `https://atlas-auth.cern.ch/device?...`
link and waits for a `[y/n]`. Open the link, sign in, then answer `y` in the terminal. Claude
cannot answer that prompt for you, so it will ask you to run the command yourself. The token
is saved in `~/.pathena/.token` and refreshed automatically.

## Using the script directly

The script is `skills/panda-grid-tasks/scripts/bigpanda.py`:

```bash
setupATLAS; lsetup panda
python3 bigpanda.py -d --stats             # refresh and summarise all your tasks (last 15 days)
python3 bigpanda.py -s running --errors    # failed jobs grouped by error
python3 bigpanda.py -n 'v02&&~data' --dw   # task names of done tasks
python3 bigpanda.py --dw --ext _TREE       # output container names (stream suffix from your prun config)
python3 bigpanda.py -n v01 --retry         # asks for confirmation
python3 bigpanda.py -h                     # all options
```

## Adding features

Add a new folder under `skills/<name>/` (with its own `SKILL.md` and `scripts/`). Put MCP
servers in `.mcp.json`. Avoid hooks: Claude Code sessions run over SSH (e.g. from the desktop
app) don't run plugin hooks, so anything important belongs in a skill (its description is
always in Claude's context). Keep grid-specific setup (proxy, `/cvmfs`)
out of features that don't need it, and bump `version` in `.claude-plugin/plugin.json`.

## Migrating from panda-grid-tasks

This plugin contains the `panda-grid-tasks` skill. Disable or uninstall `panda-grid-tasks`
when you enable `atlas-utils`, so the skill isn't loaded twice.

## Changelog

- 0.3.0: removed the VOMS proxy SessionStart hook (it doesn't run in SSH sessions); the
  `grid-workflow` skill now loads before any Rucio/AMI call and checks the proxy with
  `rucio_voms_proxy_info`.
- 0.2.0: renamed to `atlas-utils`; added the `grid-workflow` skill, a VOMS proxy
  SessionStart hook and the `rucio-atlas` / `ami` MCP registration.
- 0.1.0: `panda-grid-tasks` (bigpanda status, errors, retry/kill).
