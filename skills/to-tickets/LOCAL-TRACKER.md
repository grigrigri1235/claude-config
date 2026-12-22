# Local tracker

Where specs, tickets and maps live when no issue tracker has been named for the project. Shared by `to-spec`, `to-tickets`, `implement-spec` and `wayfinder`. Everything is a markdown file in `.scratch/` at the repo root.

## Files

- **Spec**: `.scratch/<feature-slug>/spec.md`
- **Ticket**: `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, one file per ticket, numbered from `01`
- **Map** (`wayfinder`): `.scratch/<feature-slug>/map.md`, with its child tickets in `issues/` beside it

## Lines near the top of a ticket

- **Status**: starts as `ready-for-agent` for a build ticket or `open` for a map ticket, then `claimed`, then `resolved`
- **Blocked by**: the tickets that must be `resolved` first, or "None"
- **Type** (map tickets only): `research`, `prototype`, `grilling` or `task`. This stands in for the `wayfinder:<type>` label

## Operations

- **Publish**: create the file, and its folder if needed.
- **Frontier**: the tickets that are not `claimed` or `resolved` and whose blockers are all `resolved`. Lowest number first.
- **Claim**: set the status to `claimed` and save, before any work.
- **Comment**: add it under a `## Comments` heading at the bottom.
- **Resolve or close**: set the status to `resolved`. For a map ticket, first write the answer under an `## Answer` heading.

A git worktree doesn't hold uncommitted files, so give subagents the absolute path to the spec and ticket.
