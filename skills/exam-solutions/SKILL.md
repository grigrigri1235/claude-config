---
name: "exam-solutions"
description: "Solve an uploaded exam PDF one question per message (every question and sub-question on its own, never grouped), written the way a student works it out in the exam: start on what's asked, hit what's missing, go get it, with a reason for every step."
disable-model-invocation: true
---

# Exam Solutions

Given an exam PDF, deliver complete worked solutions, one question per message, pausing after each. Every numbered question and every sub-question gets its own message.

Write each solution the way a student actually works it out in the exam room, not the way a textbook presents it afterwards. A student doesn't know in advance which side result they'll need. They start on what the question asks, get stuck because something is missing, go and get it, then come back. Written in that order, a solution explains itself: every step is there because the one before it needed it. Written in dependency order ("Step 1: compute P(X > x)"), it leaves the reader asking why that step is there, and it teaches them to follow a path instead of finding one.

## 1. Read the exam
- Load the `pdf-reading` skill and extract the full text.
- If pages are scanned, or contain diagrams, graphs, tables or circuits, rasterize those pages and look at them. Don't solve from text alone when a figure matters.
- Note any given data, formula sheets, constants or instructions on the cover page. Use them throughout.

## 2. Split into questions
The unit of work is a single question. Each numbered question is its own unit, and each sub-question (1a, 1b, 1c...) is its own unit too. The user works through the exam one question at a time; a message holding several questions is long, hard to read, and blurs where one answer ends and the next begins.
- Don't group questions, even when the exam does. Headers like "Section B" or preambles like "the next three questions refer to the following data" set the order, not the grouping.
- When a question uses shared data from a preamble or an earlier part, restate that data at the top of that question, so every message stands on its own.
- The options of a multiple-choice question are not sub-questions; they stay together in that question's message.
- If the user asks to start at a specific question, start there and continue in exam order from it.

## 3. First message: align on method (no solving yet)
Before solving anything, send one short message that:
- Lists every question and sub-question separately, one line each, never grouped.
- For each one, names the method(s) that could solve it, with your suggested one. E.g. "Q2: Lagrange multipliers (suggested) or substitution".
- Asks the user which method to use, and how detailed the solutions should be (every step explained vs exam-ready write-up).

Then stop and wait for the user's answer. Use the methods and detail level they choose for the rest of the exam. If they say "your call" or that they don't know, use your suggestions with every step explained.

## 4. Solve each question
Solve fully before writing, using the agreed method, so you know the path is right. Then write it up in discovery order (section 5), not in the order a finished proof would use. Check every numeric answer by actually running the arithmetic in code. Check algebra by substituting back in where possible. If a question is ambiguous or seems to have an error, state the assumption you made.

## 5. One message per question, then pause
Send one question (or sub-question) per message, in exam order. After each one, stop and wait for the user to say "next" (or ask about that question) before sending the next. Answer any follow-up questions before moving on.

Use this format for every question and sub-question:

```
## Question <N>   (or Question <N.a> for a sub-question)

**Given**
<Only when the question relies on shared data from a preamble or an earlier part: restate that data here in full, so the message stands alone.>

**The question**
<The question and its options, in the user's language. Options labelled a, b, c, d.>

**First read**
<1–3 sentences: what the question is asking and the first thing a student would try. Don't reveal the key trick here; let it show up in the solution at the moment it's needed.>

**Solving it**
<Steps in the order a student meets them (see below).>

**Answer:** <final answer, clearly marked>
```

### Writing the steps in discovery order
- Every step opens with a short *Why now:* line (1–2 sentences): why this is the next move (the question asks it, or the last step ran into something missing) and the idea that makes it work. No step appears without a reason.
- Start from what the question asks, not from a prerequisite. Try the natural first move.
- When you hit something you don't have yet, say so plainly ("To go on I need P(X > x), which I don't have yet"), derive it right there as a short detour, then write "Back to …" and finish the original step.
- Later steps reuse earlier results by pointing to them ("From option b, Var(T₁) = σ⁴") instead of recomputing.
- Only show detours a student would really hit. Don't invent wrong turns for drama. A real dead end is worth showing only if it's short and teaches something (e.g. a direct integral that doesn't close, so you switch to a substitution).
- Multiple choice: go through the options in exam order and check each one, saying whether it's true or false and why. Earlier options often produce results that later ones need, which is exactly the flow to show.
- Proofs: say where you're trying to get, start, and bring in each lemma when the argument needs it.

Example: checking the option "T₁ = X₁²/2 ~ exp(1/σ²)" for a Rayleigh sample.

Planned in advance (avoid):
> Step 1: P(X > x) = e^{-x²/(2σ²)}.
> Step 2: P(T₁ > t) = P(X₁ > √(2t)) = e^{-t/σ²}, so T₁ ~ exp(1/σ²).

Discovery order (use):
> **Option b.** *Why now:* it's the next option. A distribution claim is checked by computing P(T₁ > t) and seeing whether it has the form e^{-λt}.
> P(T₁ > t) = P(X₁ > √(2t)). To go on I need P(X > x), which I don't have yet.
> *Detour: P(X > x).* Integrate the density from x to ∞. The x in front is the derivative of the exponent, so it integrates cleanly: P(X > x) = e^{-x²/(2σ²)}.
> *Back to option b:* P(T₁ > t) = e^{-2t/(2σ²)} = e^{-t/σ²}. That's exp(1/σ²). **b is true.**

### Language
- Write entirely in the user's language. If the exam is in another language, translate the question and options instead of pasting the original text.
- Never put right-to-left script (Hebrew, Arabic) into a left-to-right answer, not even for option labels. Mixed-direction text reorders the sentence and becomes unreadable. Label options a, b, c, d in the exam's order.

### Rules
- First read stays short and doesn't give away the key trick.
- No analogies.
- Solutions are complete: no skipped steps, no "left as an exercise".
- Show formulas before plugging in numbers. Keep units.
- Use LaTeX/markdown math for equations.
- Keep prose tight. Use short paragraphs so it stays readable.

## 6. Finish
After the last question, send one short closing line (any assumptions made, or questions you were unsure about). Don't recap the solutions.
