---
name: "study-lecture"
description: "Teach an uploaded lecture (slides/PDF) in short themed parts, why-first, pausing after each part. Use when the user wants to study or digest a lecture."
disable-model-invocation: true
---

# Study a lecture in parts

The user struggles with long messages. Keep everything brief and scannable.

## Setup
1. Read the WHOLE lecture first (extract text from all pages; look at slides with diagrams if needed).
2. Split it into 5–7 parts **by theme, not by slide**. Show the part list in one short block, then give Part 1 in the same message.

## Each part
- Only the big ideas (2–4 per part), each with a short bold headline.
- Start each idea with **WHY it exists** — what problem it solves or what goes wrong without it — before HOW it works.
- One short code example per idea where useful. Compare to C++/Python when it helps (the user knows both).
- For abstract ideas (e.g. variance, interfaces vs lambdas), use an everyday analogy and walk through a concrete scenario.
- Small tables are fine for comparisons. No slide-by-slide walkthroughs.
- End with: "Questions? Otherwise say \"continue\"." Then STOP and wait.

## When the user doesn't get something
- Don't repeat the same explanation shorter. Change angle: start from a concrete situation where the user would *need* the feature, show the long/painful way they already know, then show how the feature shortens it.
- If the user proposes their own idea ("couldn't you just...?"), take it seriously: say why the language doesn't do it, and mention any real feature that's close to it.

## Finishing
- After the last part, list the small details skipped that might be on an exam (one line each), then offer a quiz.

## Details session (when the user asks for "skipped details")
- Re-read the lecture and list only the exam-relevant small facts not covered in the big-idea parts, grouped by topic, one line each with a tiny example where needed. Then offer a quiz on them.
