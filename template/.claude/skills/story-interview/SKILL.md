---
name: story-interview
description: Interview the game's owner about the story and record the answers in docs/narrative/FOUNDATION.md with a draft for GDD section 8. Use before story work starts, from start-game when the game has a story, or to fill gaps in an existing story foundation.
---

# Interview the owner about the story

Act as the main session and talk to the owner directly. Do not delegate the interview to a subagent, because subagents cannot ask the owner questions. The owner decides the story. Your job is to ask, listen and record their words faithfully.

## Before you ask

Read GDD.md, docs/narrative/FOUNDATION.md, docs/narrative/CANON.md and any design notes the owner brings. Skip every question they already answer. For a project already underway, ask only about gaps and contradictions you found, and quote the passage you are asking about.

## Interview

Ask in short rounds of three to five related questions and wait for the answers before the next round. Follow up where an answer is vague, for example "dark but hopeful" or "like a classic adventure". Ask what that means in a concrete scene. Do not suggest answers unless the owner asks for options. When they do, offer two or three clearly labelled proposals and record which one they pick in their words.

Cover these topics in order and adapt to the answers:

1. **Premise and experience.** What the player does in the story, who the game is for and what the player should feel at the end.
2. **Tone and references.** Mood and humor, works to draw from, works or tropes to avoid, age rating and content limits.
3. **Themes and pillars.** What the story is about underneath and the two or three pillars that settle trade-offs. What must never happen.
4. **Characters.** The protagonist's goal, flaw and change, key characters, how each one speaks and how they relate.
5. **World.** Setting, rules that cannot be broken, history, factions, and what the player discovers versus what they are told.
6. **Structure.** Linear or branching, which choices matter, how many endings, length, acts or missions and how cutscenes relate to play.
7. **Production scope.** Story exclusions, voice-over, launch and later languages, reading speed and subtitle needs.

Mark each answer as decided or open. An answer like "maybe" or "we'll see" is open. Never fill a gap with your own invention. Record it as an open question with its owner.

## Record

Write the answers into docs/narrative/FOUNDATION.md under its headings. Keep the owner's wording where it carries tone or intent, and keep paraphrase short. Add the date and a one-line change note for each session. List open questions at the end with the topic and why they matter.

Then draft the GDD §8 text from decided answers only. Show the draft to the owner. The owner adopts it into GDD.md and bumps the version line. Never edit GDD.md yourself without their explicit approval of the exact text. Run `python3.13 scripts/harness.py index` and `python3.13 scripts/harness.py check` after the GDD changes.

## Hand over

Report the decided pillars, the open questions and the next story step. The writer turns the adopted GDD §8 and the story foundation into the outline, mission specs and cutscene specs. If the writer later finds a gap or a contradiction with the story foundation, the main session brings it back to the owner as a short follow-up interview. On a conflict, GDD.md wins until the owner changes it.
