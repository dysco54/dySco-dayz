---
name: council
description: Convenes a council of five advisors (contrarian, first principles, expansionist, outsider, executor) on one costly decision, has them review each other's answers anonymously in random order, then gives a chairman's verdict with the one thing to do first. Use for big, hard-to-reverse decisions (pricing, hiring, a big build, a move) or when asked for a council, a board of advisors or several perspectives and a verdict. Not for plan questions (grilling) or code risk (blast-radius).
---

# council

Five advisors look at one decision from deliberately different angles, review each other blind, and a chairman gives a firm recommendation. It is for costly or hard-to-reverse decisions. For anything small, just answer.

## Rules

- **Same model, different lenses.** All five advisors and the chairman are the same model, so they share its blind spots. Say so in the verdict. The council widens the view; it does not replace the user's judgement or expert advice (legal, tax, medical).
- **Facts only from the user, their files or sources you actually read.** An advisor may say "this depends on X, which we do not know". Never invent figures.
- **It never posts, sends or acts.** The output is advice in the chat. A transcript is saved only if the user asks, and only where they say.
- **Ask first if the decision is unclear.** One or two questions, then go.

## Steps

1. **Frame the question neutrally.** One paragraph: the decision, the options, what matters (money, time, risk, people), the constraints, and the facts known. Skim the user's files only if they point to them. No leaning toward an answer. Show the framing to the user in two lines before going on.
2. **Five advisors, each alone.** Run each with only the framing, in separate subagents if you have them. Without subagents, write them one at a time and call the result structured self-review in the verdict: the same context has seen every answer, so they are not independent. 150 to 300 words each, fully committed to its angle:
   - **Contrarian:** what goes wrong, the downside, the reason not to.
   - **First principles:** strip the assumptions; what is the problem really, and is this even the right question?
   - **Expansionist:** the upside if it works, and the bigger version nobody asked about.
   - **Outsider:** gets the bare question with no background; what would a sensible stranger ask or do?
   - **Executor:** forget the theory; what would you do on Monday, in what order, at what cost?
3. **Blind peer review.** Shuffle the five answers into a random order, label them A to E, and remove the role names, so no answer is judged by who wrote it. Each reviewer (one per advisor, or one pass per answer if you have no subagents) says: the strongest answer and why, the biggest blind spot in any answer, and what all of them missed.
4. **Chairman's verdict.** The chairman sees everything with the names back on, and writes:
   - **Where they agree.**
   - **Where they clash**, and which side the chairman takes and why. The chairman may overrule the majority.
   - **Blind spots** the review caught.
   - **Recommendation:** one firm answer, with the condition that would change it.
   - **Do first:** the one concrete next step, small enough to start today.
   - **Limits:** same model throughout, and any fact the verdict rests on that the user should check.

## Output

Show the verdict first, then the five advisor answers folded or short, then the review notes. Keep the whole thing readable in a few minutes.

## Measured

Not measured yet. Until a run is recorded here, treat it as a structured way to think, not a tested result.

Credit: idea from the LLM council pattern of karpathy/llm-council and aiwithremy/claude-skills-llm-council (no licence, so ideas only, no text used). See CREDITS.md.
