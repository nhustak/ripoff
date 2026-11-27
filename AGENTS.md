# AGENTS.md — nhustak/ripoff (repo-level override)

This file overrides the global `C:\Project\_instructions\AGENTS.md` **where they conflict**.
Everything not overridden here still applies.

## Git, PR, merge and release override

Owner's local override (Nick Hustak): "you are allowed to commit pr & merge".

On `nhustak/ripoff` the agent may, end to end and without per-commit approval:

- commit and push straight to `main`;
- open PRs and merge its own PRs;
- publish GitHub releases versioned `YYYY.MM.DD.N`, tagged `v<version>`
  (built with `tools/publish.ps1`).

This replaces the global "HARD STOP: NEVER COMMIT unless the user explicitly says to commit" rule for this repo only.

## Git safety (still applies)

- Run git steps one at a time, never in parallel.
- Stage explicit file paths; do not use `git add -A` when other agents may be working.
- Never force-push or rewrite pushed history.

## Workspace

Work from a clone under `/workspace` on the bot's computer unless Nick explicitly directs otherwise.

## Repo rules

- Never print or copy secret values.
- Never guess. Label anything unverified `UNCHECKED` and cite `file:line`.
- Arcade mode is frozen at the `arcade-v1.0` baseline and must stay identical.
  New gameplay goes in Enhanced mode, with an options-page switch where it makes sense.
- The original ROM under `rom/` is for disassembly / MAME reference only and must never ship with the remake.
- Never remove functionality without asking.
- Scope is strictly `nhustak/ripoff`.

## Global rules

All non-conflicting rules from `C:\Project\_instructions\AGENTS.md` and its applicable skills
(`commit-push-safe`, `csharp-dotnet`) still apply, including ending every completed run with the run line:

`[CWD] | [repo] | [branch] | [clean|dirty]`
