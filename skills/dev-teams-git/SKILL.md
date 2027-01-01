---
name: dev-teams-git
description: subagent workflow with git
disable-model-invocation: true
---
1. Start the watchdog in the same message as the first subagent.
2. Subagents do all reading, building, testing, checking and posting. The main session does none of it.
3. main session context is really holy. at every point of the conversation it should hold just enough context to understand the conversation and to know how to delegate tasks 

## Main session

- Follow the `/chief-of-staff` skill.
- Details go in files. An agent reports the result, what blocks or is still open, and the file path.

## Teams

| Team | Spec | Implements | Runs |
|---|---|---|---|
| Dev | Opus | Sonnet | |
| Test | Opus | Sonnet | Haiku |

**The two teams are fully independent.** No agent works in both, for any feature.

- Both start from the same requirements, approved by the user. Before either team starts, the requirements name every public interface the tests need: commands, functions, files, inputs, outputs.
- The test team writes its own spec from the requirements. It doesn't read the dev spec, code or reports.
- Each team has its own worktree and branch.
- Everything between the teams goes through the main session.
- Every code change follows `../tdd/SKILL.md`. Put that file's full path in each brief.
- The developers' own tests don't replace the test team's tests.

### When a test fails

- The dev team gets only what was done, what was expected and what happened.
- The dev team doesn't edit the test team's files. The test team doesn't edit code.
- If the dev team says the test is wrong, a fresh Opus from neither team judges that before anyone changes the test.

## Review

Each job gets one short review by one fresh Opus, for serious faults only.

## Watchers

They stay on the whole time, with no time limit.

- **Watchdog.** It looks for any subagent over the time or context limit. It has that agent save its work, write what is done and what is left, then stop. A fresh agent goes on from there.

## agents

| Setting | Default |
|---|---|
| Working agents at a time (watchers not counted) | about 10 |
| Time limit for one agent | 10 minutes |
| Context limit for one agent | 150k tokens |
| Report to the main session | at most 40 words |
| Specs, reviews, judging, teammate messages | Opus 5.6 |
| Writing code and tests | Sonnet |
| Running the test team's tests | Haiku |
| Watchdog| Haiku medium |

## Git

- One job, one branch, one worktree. Never work straight on the main branch or on another team's branch.
- Make small commits, sorted by type of change (feature, refactor, change logic...).
- Stage files by name.
- Unfinished work saved at a forced stop starts with `wip:`.
- If there is a remote, fetch before starting and before joining.
- Join with a merge commit, then run the near tests.
- A join into the main branch needs a fresh review that says "ready", and the full test run.
- An agent deletes only a folder it made itself. It runs `ls` on it first and writes out the full path, never a variable or a guess.
