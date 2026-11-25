---
name: grid-workflow
description: Load before the first rucio-atlas or ami MCP call of a session (it starts with a VOMS proxy check), and whenever one fails - "Cannot connect to the Rucio server" usually means an expired VOMS proxy, not a server outage. End-to-end ATLAS grid workflow and which tool to use at each step - VOMS proxy check, PanDA task status, output container names, Rucio sizes/file counts/replicas, AMI metadata and cross-sections, rucio download, and diagnosing tasks stuck in pending. Use when the user works with grid outputs or datasets (rucio, AMI, dataset sizes, replicas, downloading ntuples), when a Rucio/AMI call fails with "Cannot connect", or when a grid task is stuck pending or "brokerage failed".
---

# ATLAS grid workflow

Which tool to use at each step of the grid workflow, and the known pitfalls. For task
status, progress, errors, retry and kill, use the `panda-grid-tasks` skill.

| Step | Tool | Needs |
|---|---|---|
| Task status, progress, failed jobs, retry/kill | `panda-grid-tasks` skill (`bigpanda.py`) | OIDC token (not the proxy) |
| Output dataset names | `bigpanda.py --dw` | OIDC token |
| Sizes, file counts, events, replicas, rules | `rucio-atlas` MCP tools | VOMS proxy |
| Metadata, cross-sections, AMI tags, sample validity | `ami` MCP tools | VOMS proxy |
| Download | `rucio download` (CLI, in the user's terminal) | VOMS proxy |

MCP tool names may carry a plugin prefix (for example `mcp__plugin_atlas-utils_rucio-atlas__rucio_list_files`
instead of `mcp__rucio-atlas__rucio_list_files`). Look for the short name (`rucio_list_files`).
If the tools are not loaded yet, search for them with ToolSearch before saying they are missing.

## 1. VOMS proxy first

Rucio and AMI (MCP and CLI) need a valid VOMS proxy. Before the first Rucio/AMI call of a
session, and after any connection error, check it with the `rucio_voms_proxy_info` MCP tool.
It runs `voms-proxy-info` locally, without contacting the Rucio server, so it answers even
when the proxy has expired, and it returns at once. Look at `timeleft`.

If that tool is not available (no rucio-atlas MCP on this machine), use the shell instead.
`setupATLAS` takes about 10 s, so do it only then:

```bash
source /cvmfs/atlas.cern.ch/repo/ATLASLocalRootBase/user/atlasLocalSetup.sh -q
voms-proxy-info --timeleft      # seconds; 0 or an error means no valid proxy
```

If the time left is 0 (or the tool reports no proxy), or under about an hour for long work,
the user must renew:

```bash
voms-proxy-init -voms atlas -valid 96:00
```

It asks for the grid certificate passphrase, which you cannot type. If a tool for running
commands in the user's terminal tab is available, start it there (after the `source` line)
and let them type the passphrase; otherwise ask them to run it. Do not try it in your own
Bash with stdin closed.

**Pitfall:** with an expired proxy the `rucio-atlas` MCP only says
"Cannot connect to the Rucio server". It does not mean the server is down. Check the proxy
before concluding anything, and do not fall back to the `rucio` CLI (it fails too, with
`SSLV3_ALERT_CERTIFICATE_EXPIRED`). If the proxy is fine and the MCP still cannot connect,
`rucio_ping` / `rucio_whoami` tell whether it is the server or the account.

## 2. Task status

Use the `panda-grid-tasks` skill. bigpanda uses the OIDC token in `~/.pathena/.token`, so
it works even when the proxy has expired.

## 3. Output container names

```bash
python3 <panda-grid-tasks-skill-dir>/scripts/bigpanda.py --dw       # done tasks
```

`--dw` prints the task names. The real output containers are
`<taskname without trailing slash>_<STREAM>`, where the stream suffix comes from the user's
prun output configuration. For example, easyjet ntuples are `_TREE`:
`bigpanda.py --dw --ext _TREE`. Don't assume the suffix: check one task's output datasets
first (`bigpanda.py -i TASKID --all` shows `datasets[].containername`), or list the user's
scope with `rucio_list_dids`.

## 4. Sizes, file counts, events, replicas

Use the `rucio-atlas` MCP tools, not the `rucio` CLI:

- `rucio_list_files` - files with `bytes` and `events` per file; sum them for the container.
- `rucio_get_did` / `rucio_get_metadata` - container/dataset totals and metadata.
- `rucio_list_content` - datasets inside a container.
- `rucio_list_dataset_replicas` / `rucio_list_container_replicas` - which RSEs hold the data
  and whether replicas are complete.
- `rucio_list_did_rules`, `rucio_list_account_rules`, `rucio_get_local_account_usage` - rules and quota.
- `rucio_whoami` - check the account the MCP authenticates as.

The deployed server is read-only: it cannot add or delete rules. Use the CLI for that, with
the user's confirmation.

**Pitfall:** if you ever must use the CLI, `rucio list-files` prints sizes with units
(`55.017 kB`, `1.2 GB`), so summing that column numerically is wrong. Use `--csv` and convert
units, or better, use the MCP, which gives bytes.

Report sizes in human units (GB/TB) with the number of files, and say which containers are
incomplete or missing.

## 5. Metadata and cross-sections

Use the `ami` MCP tools (`ami_get_dataset_info`, `ami_lookup_xsec`, `ami_get_physics_params`,
`ami_get_ami_tag`, `ami_validate_sample`, ...). They need the VOMS proxy too.

## 6. Download

Downloads are long and belong in the user's terminal, not in your Bash call. Write the
container names to a file and give the user the command:

```bash
source /cvmfs/atlas.cern.ch/repo/ATLASLocalRootBase/user/atlasLocalSetup.sh -q
lsetup rucio
rucio download --dir <target-dir> $(cat containers.txt)
```

Check free space at the target first (`df -h`), using the total size from step 4.

## 7. Tasks stuck in `pending`

When a task stays `pending` and its error dialog says something like
`no candidates. brokerage failed`:

1. Get the task's `errordialog` (`bigpanda.py -i TASKID --all`). It links to a JEDI log.
2. The log is gzipped: `curl -s 'URL' | gunzip | tail -100`.
3. Usually the input data are only at a few sites and their queues are capped or full, so
   brokerage finds no candidate site. Report which sites hold the input and why each was
   rejected.
4. Normally the right action is to wait: JEDI retries brokerage by itself. A retry does not
   help. If it stays stuck for days, the user can ask for a replica of the input at another
   site (a Rucio rule) or contact DAST.
