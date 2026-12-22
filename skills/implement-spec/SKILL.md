---
name: implement-spec
description: "Implements an approved spec and its tickets in code, one subagent per ticket, on a single integration branch. Use only when the user asks to implement a spec or tickets that already exist."
---

You have been provided a spec. This spec should have tickets associated with it, describing how to implement the spec.

Use the project's issue tracker if you have been told which one it is. Otherwise use local files in `.scratch/`, as [`LOCAL-TRACKER.md`](../to-tickets/LOCAL-TRACKER.md) describes, and tell the user so.

Start only when the user has approved the plan or its tickets. That one yes covers the whole build. If you can't tell whether they did, show the ticket list in a few lines and wait.

The goal is the entire spec implemented on a single **integration branch**, with every ticket resolved the way the issue tracker closes work.

The tickets are not a list of steps. They are a **task graph** with blocking relationships between them. This means there is always a **frontier** of tickets which are ready to be grabbed.

Start every subagent with a fresh context window.

Keep messages to and from subagents short. Each brief still states the goal and what it is for, how the result will be checked, what must stay unchanged, what the user has already approved, where the output goes, and what to do when stuck (decide and note it, or come back to you). Leave the steps to the subagent. Communicate the rest through **context pointers**: to the spec, tickets, research notes, and previous commits. Don't duplicate information already available via pointers.

**Implementer subagents** should be run in the background where possible for maximum concurrency.

## Steps

1. Read the spec and tickets to understand the task graph. List the test **seams** the user agreed in the spec. If a ticket needs a seam that isn't there, propose it and settle it with the user now, before any subagent starts: an implementer subagent can't ask them.

2. (optional) Use an **exploration subagent** to conduct any exploration required by the tickets - relevant codebase files or external documentation. Ensure the exploration subagent can save files - it should save its markdown notes in a directory outside the repo, accessible by all future subagents. This lets **implementer subagents** focus on implementation rather than exploration.

3. Create the integration branch. If the issue tracker closes work through PRs, or the user asks for one, open a draft PR after the first merge in step 5 (a branch with no commits ahead of main can't open one), marked as closing the spec and tickets.

4. Use a fresh **implementer subagent** for each ticket, each in its own worktree on its own branch. Each implementer subagent:
   - confirms its worktree is based on the integration branch before starting, and resets onto it if not;
   - gets the ticket's agreed seams in its brief, marked as confirmed by the user;
   - calls the Skill tool with `tdd` to build the ticket at those seams;
   - merges the integration branch tip into its own branch, runs the ticket's tests, and reports the command and its output

5. Once an **implementer subagent** completes, check that its report has the test output, and send it back if not. Then merge its work to the integration branch with a **merger subagent**.

6. If this changes the **frontier** of available tickets, kick off more **implementer subagents** to work on the new tickets. This allows for maximum concurrency.

7. Once all tickets are complete, call the Skill tool with `code-review` on the integration branch. Give the findings to a single fresh **implementer subagent**. It checks each one against the code, fixes the real ones, then runs the full test suite once. It reports the test output, and the findings it rejected with the reason.

8. If a draft PR exists, mark it ready for review. Otherwise, resolve each ticket the way the issue tracker closes work, and report the integration branch.

9. Clean up all **implementer subagent** worktrees.
