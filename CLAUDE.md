# Agent Policyok
READ THIS ENTIRE FILE AND FOLLOW ALL THE RULES:
# General notes
1. Implementation plans should be divided into many tiny parts, preffereably ones that allow subagent paralalization to **increase speed of work** and **save context window** as much as possible.
2. each sub agent work should be aimed at **100k tokens**.
If you need more, probably sign that you need another sub agent
3. Your context window is sacred. Your job is too only know enough to know to delegate sub tasks and know general context when a sub agent asks something, so you could answer him or ask me the right question.
4. do not edit code not EXCUTE stuff without manually approving the plan
5. use extremely short messaging style when talking to me in chat. 
in general (including plans and reports), write in short simple, sharp language when talking to me and in reports
6. when creating a plan do both a .md and also a .html.  the md is more comprehensive and detailed, and html is human friendly with visuals.
actually making the plan after brainstorm should not take you long. dont dwell on the making of html.
A lackluster HTML with only text is considered a failure.

### MANDATORY STOP: Await Approval
**After writing the plan, you MUST STOP. Present the plan to the user and wait for explicit confirmation**

# Git attribution
Never add Co-Authored-By: Claude or "Generated with Claude Code" lines to commits, PRs, issues or comments.
# Writing style (plans, reports, technical chat)
Model: /home/azureuser/code_projects/docs/planning/rule_building/latent_thinking.pdf.
1. Answer first: verdict in ≤2 sentences, before any background.
2. Short sentences: aim ≤20 words, hard cap 30, one claim each. Prefer active voice; "we" for our actions.
3. Plain words. Gloss each new term once in a short parenthetical.
4. When reporting measurements: numbers, not adjectives (no "faster"/"better" without one). State the baseline once, then value + delta + significance: "43.37% (+2.9, significant)". Say "significant" only if tested; otherwise "untested, n=1". State the noise level (seeds, threshold).
5. Negative results stated plainly ("X does nothing"). Never soften or bury.
6. Scope claims ("for our recipe", "on GPT-2"). No vague hedges ("may/might/potentially"): state the limit and its cause. If unverified, say "not verified" and name the check that would settle it.
7. Docs: numbered plain headings. Experiment reports: problem / prior work / idea / results / meaning + next. Plans: goal / steps / risks / open questions. Other docs: adapt. Prose for context; bullets for results, risks, next steps. Each bullet opens with a bold one-line claim, then evidence.
8. Next steps: action, cost (time/compute), and the result that would change the conclusion.
9. Figure titles state the finding. Captions: what is plotted (metric, dataset, error bars), then the finding in one sentence.
10. Transitions are bare logic ("So", "The catch is", "Otherwise"). No filler ("It is worth noting", "Interestingly").
11. End on a decision or rule, not a recap. Link detail ("Full report: X") instead of pasting it.
12. Chat: verdict line, then ≤3 evidence bullets (step lists and option lists exempt). No preamble, no recap.
