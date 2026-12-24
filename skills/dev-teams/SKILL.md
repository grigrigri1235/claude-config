---
name: dev-teams
description: Builds and checks work with separate dev and test teams of subagents, led by a main session that keeps its own context very small. Use only when the user asks for dev teams, because it starts many agents.
---

# Dev teams

The main session leads. One team builds, another team checks, and watchers keep both healthy.
"Test" here means any check that can be run again. In a data project that can be a known input with a known answer.

## Settings

Change the defaults here. Values for one project go in its notes, and those win over this table.

| Setting | Default |
|---|---|
| Working agents at a time (watchers not counted) | about 10 |
| Time limit for one agent | 10 minutes |
| Context limit for one agent | 150k tokens |
| Report to the main session | at most 40 words |
| Specs, reviews, judging, teammate messages | Opus 5.6 |
| Writing code and tests | Sonnet |
| Running the test team's tests | Haiku |
| Watchdogד| Haiku 5.5, effort medium |
| Shared requirements | set at the start |
| Notes | set at the start |

## Main session

- Run as chief of staff: follow '/chief-of-staff' skill
- Your context is holy. Subagents do all reading, building, testing, checking and posting.
- Take in only very brief updates. Leave plans, code and reports to subagents.
- Details go in files. An agent reports the result, what blocks or is still open, and the file path.

## Teams

| Team | Spec | Implements | Runs |
|---|---|---|---|
| Dev | Opus | Sonnet | |
| Test | Opus | Sonnet | Haiku |

**The two teams are fully independent.** No agent works in both, for any feature.

- Both start from the same requirements, approved by the user.
- The requirements name every public interface the tests need: commands, functions, files, inputs, outputs. This is written before either team starts.
- The test team's Opus writes its own test spec from the requirements. It doesn't read the dev spec, dev code or dev reports.
- Each team has its own worktree and branch.
- The teams don't message each other. Everything between them goes through the main session.
- Every code change follows `../tdd/SKILL.md` and is good clean code. Put that file's full path in each brief.
- Developers write their own tests too. Those don't replace the test team's tests.

### When a test fails

- The dev team gets only the failing behaviour: what was done, what was expected, what happened.
- The dev team doesn't edit the test team's files. The test team doesn't edit code.
- If the dev team says the test itself is wrong, a fresh Opus from neither team judges the claim. Neither team changes the test before that verdict.

## Git

- One job, one branch, one worktree. Never work straight on the main branch or on another team's branch.
- Make small commits: one change each, with its tests, after the tests near the change pass.
- Unfinished work saved at a forced stop starts with `wip:`.
- The message says what changed and why, in plain words.
- Stage files by name, never `git add -A`. Keep out keys, databases, caches and logs.
- If there is a remote, fetch before starting and before joining.
- Join with a merge commit. Run the near tests after it.
- No force push and no rewriting of pushed commits. No `reset --hard` or `clean` over someone's changes.
- The user's uncommitted files stay untouched.
- An agent deletes only a folder it made itself. It looks inside with `ls` first and writes out the full path, never a variable or a guess. An agent once deleted another job's folder that way.
- A join into the main branch needs a fresh review that says "ready", and the full test run.

## Pace

- Each job gets one short review by one fresh Opus. It looks for serious faults only. There is no second or third review part.
- Test runs, reviews and joins start as soon as they can, side by side.

## Watchers

They stay on the whole time. The time limit doesn't apply to them.

- **Watchdog.** It looks for any subagent over the time or context limit. That agent is shut off cleanly: it saves its work, writes what is done and what is left, then stops. A fresh agent goes on from there.