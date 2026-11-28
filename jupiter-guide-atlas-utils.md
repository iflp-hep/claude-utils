## Claude plugin: atlas-utils

`atlas-utils` is our team's Claude Code plugin with shared ATLAS tools and instructions.
For now it covers the grid workflow:

- **PanDA tasks:** status, progress, failed jobs grouped by error, retry/kill (Claude always asks first).
- **Outputs:** output container names for done tasks, and the download list.
- **Rucio:** sizes, file counts, events, replicas and rules, through the `rucio-atlas` MCP server (read-only).
- **AMI:** dataset metadata, cross-sections and AMI tags, through the `ami` MCP server.
- **Pitfalls:** VOMS proxy checks, and tasks stuck in `pending` ("brokerage failed").

### Install

1. Make sure Claude Code is version 2.1.273 or later (`claude --version`) and that you are
   signed in with your claude.ai account in our organization (`/status`; not an API key).
   If you upgraded after signing in, run `/login` again.
2. Add the plugin. Either open
   https://claude.ai/customize/plugins/plugin_017rkacj7nB91rajL94jA2Zd and add it there, or,
   from a terminal:

   ```bash
   claude plugin marketplace add --claudeai claudeai-organization-library
   claude plugin install atlas-utils@claudeai-organization-library
   ```

   If `claude plugin marketplace list` shows no organization library under `From claude.ai:`,
   ask the team admin.
3. If you had set up the Rucio/AMI MCP servers yourself, remove your copies so the tools
   aren't loaded twice (the plugin registers them):

   ```bash
   claude mcp remove rucio-atlas -s user
   claude mcp remove ami -s user
   ```

4. If you had `panda-grid-tasks`, turn it off: `atlas-utils` includes it.
5. Start a new session. Plugins and their updates are picked up when a session starts.

### Before using it

- **VOMS proxy (for Rucio and AMI):**

  ```bash
  setupATLAS
  voms-proxy-init -voms atlas -valid 96:00
  ```

  Claude checks the proxy before Rucio/AMI calls and asks you to renew it, but it can't type
  your passphrase. If Rucio says "Cannot connect to the Rucio server", the proxy has almost
  certainly expired.
- **bigpanda login (once in a while):** the first task check prints an
  `https://atlas-auth.cern.ch/device?...` link. Run the command Claude gives you in a
  terminal, open the link, sign in, and answer `y`. The token is kept in `~/.pathena/.token`.
- **Rucio account:** if yours differs from your jupiter username, set `RUCIO_ACCOUNT` before
  starting Claude.

### Try it

- "Check my grid jobs"
- "Why did task 12345678 fail?"
- "How big are the v02 ntuples and where are they?"
- "Give me the rucio download list for the done tasks"
- "Why is this task still pending?"
