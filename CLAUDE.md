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