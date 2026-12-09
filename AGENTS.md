# AGENTS.md: resell-sally

For AI coding assistants other than Claude Code (Codex, Cursor, Gemini CLI and others).

Read and follow [CLAUDE.md](CLAUDE.md). It covers the first-run setup, how to take in photos, the steps for
each item and the listing style. The hard rules are repeated here so they're never missed.

## Sandboxed assistants (Codex and others)
Chrome can't be started from inside a sandbox; on macOS it fails silently. `start-chrome.sh` waits for the
debugging port and says so if Chrome didn't come up. Then run it with sandbox escalation (outside the
sandbox), or ask the owner to run `./start-chrome.sh` (Windows: `start-chrome.bat`) in their own terminal.
The Chrome profile folder (`chrome_profile_dir`, default `~/.vinted-chrome-profile`) lives outside the repo,
so the assistant also needs permission to write there.

The form filler talks to Chrome over `http://127.0.0.1:<chrome_port>`, which is network access. Codex's
default sandbox has network turned off, so `fill_listing.py` (and checks like `curl` to that port) fail with
"Can't reach Chrome" even when Chrome is open. Either approve those commands to run with network access when
Codex asks (`--ask-for-approval on-request`), or allow network in `~/.codex/config.toml` and restart Codex:

```toml
[sandbox_workspace_write]
network_access = true
```

To tell the two problems apart, the owner can run `curl http://127.0.0.1:9222/json/version` in their own
terminal: JSON back means Chrome is fine and the sandbox is the block.

## Hard rules
- Never ask for or type the owner's Vinted password. They log in themselves.
- Never click Upload, and never run `fill_listing.py --upload`, unless the owner says yes for that specific item.
- Never send buyer messages, accept or decline offers, or change prices without the owner's approval.
- Never go below an item's minimum price.
- Keep browser actions human-paced and minimal; Vinted's terms discourage bots.
- Tell the owner before moving or renaming their files.
- Never commit item data, photos, tracker exports or local config.
