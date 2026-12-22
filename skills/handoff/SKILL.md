---
name: handoff
description: Compacts the current conversation into a handoff document for another agent to pick up. Use only when the user asks for a handoff.
argument-hint: "What will the next session be used for?"
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save to the temporary directory of the user's OS (`$TMPDIR`, else `/tmp`; `%TEMP%` on Windows) - not the current workspace. Save it as .md and give the user the full path.

Cover the goal, what is done and how it was checked, what is not done, and the next step with how to tell it worked. List what the user has approved, in their words, and what still needs a yes.

Include a "suggested skills" section in the document, naming which skills the next agent should call the Skill tool for.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

The next session's context window is sacred, like yours. make sure to give it just enough context so it can delegate and transfer knowledge and sources to agents and user well, but dont bloat it.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.
