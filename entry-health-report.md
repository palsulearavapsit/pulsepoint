Checked **62** linked repositories via the GitHub API.

These are problems a link checker cannot see: a renamed or archived repository still returns HTTP 200, so the weekly link sweep passes it clean.

### Gone (404) - 3

Deleted or made private. Remove the entry, and check whether anything else cites it.

- `1nc0gn30/grok-bot-for-linux-and-android` (in plugins.json)
- `AgentMindCloud/grok-bot-super` (in plugins.json)
- `Heyvhuang/werewolf-gamemaster` (in plugins.json)

### Renamed - 1

The link still resolves by redirect, but it credits the wrong owner and breaks if the old name is reclaimed.

- `wolfqing/OpenGrokBot` is now **`wolfqing/OpenSuperBot`** (in plugins.json)

### Archived - 1

Read-only upstream. Either label the entry or replace it with a maintained successor.

- `tavily-ai/tavily-grok-plugin` (last push 2026-11-10) (in plugins.json)

---
*Automated weekly entry-health check. Advisory only, never blocks a pull request.*
