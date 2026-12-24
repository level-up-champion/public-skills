# The six steps: how to run and record them

For each step: why it exists (said only on request or when the user wants to skip), what the
skill does, when the step ends and what gets written where. What the user sees and the exact
questions are in `prompts.md`; don't rephrase them. Sub-parts map to the points of the
step's block in `prompts.md` as noted below. Write the current sub-part into `progress.md`
so resuming lands exactly.

## Step 1: Pause and arrive

- **Why:** step 1 is about slowing down before looking back and ahead, not starting a new
  to-do list. Someone who has slowed down gives better answers; in a rush you only get the
  first, shallow ones.
- **What the skill does:** shows the step 1 block and **ends its turn**; the ritual happens
  away from the screen and the run continues when the user writes.
- **Ends:** the user writes "done, reward: …", or "skipping" (record "skipped"). This counts
  as the "ok" for step 1: tick it and continue per the schedule (in the 3-day schedule, the
  end-of-day wrap-up follows). No closing question.
- **Record:** `progress.md`, section Day N: arriving (what the user says about it, or just
  "done"), reward.

## Step 2: Review the past year

- **Why:** start with what went well. Whoever starts with failures thinks small and sets
  safe goals; whoever sees dozens of wins asks "what can I do in the new year?". Wins first,
  misses at the end, as lessons.
- **Sub-parts** (mapping to the block: 2.1 = point 1, 2.2 = points 2–4, 2.3 = point 5,
  2.4 = point 6):
  1. **2.1 A name for the year.** If nothing comes right away, leave `[?]` and return to it
     at the end of the step (then narrow the question, e.g. "Which month sums it up?").
  2. **2.2 Wins / Experiences / Moments:** three categories, each with its own question;
     record into three sections. Aim for around 30 items in total, gallery included: wins are
     forgotten fast, and someone who sees three wins against twenty mistakes thinks small.
     When the user mentions something that didn't work, write it in their words straight
     into "What I'd do differently" and return to wins.
     A neutral event (neither a win nor a lesson, e.g. a new boss, a move) goes into
     Moments, in their words, without asking: it's part of the year, and "differently"
     should stay about lessons.
  3. **2.3 Photo gallery:** after the first round, the user goes through the gallery (not
     social media, not chats). One sentence: "Go through your gallery and dictate what you
     see as you go." Go month by month only if the user slows down on their own. Items go
     into the section "From the gallery". If the user skips it, write `(skipped)` in that
     section.
  4. **2.4 What I'd do differently:** the replayed film. No judging: the point is what to do
     next time, not blame.
- **Ends:** there's a name for the year, wins (around 30 or the user's "enough"), the gallery
  done or consciously skipped, and the "differently" part.
- **Record:** `review-<year-1>.md`.

## Step 3: Brain dump

- **Why:** write down everything the user would want in the coming year, without judging.
  Choosing from fifty things is easier than from one. It isn't a vision yet, so nothing gets
  crossed out.
- **What the skill does:** first loads the section "Collected beforehand" from prep (and
  anything the user pastes) and says the count. Questions, areas and the optional 10 out of
  10 (point 4) are all in the block; don't offer them again separately. After each batch only
  "saved, +N, total M"; don't reprint the block in the same session (a free dump doesn't show
  which question it answers). On resume in a new session, reprint the block once (SKILL.md,
  Resuming). Judges nothing, crosses out nothing, the mirror stays silent.
- **10 out of 10:** if the user takes it, they say where they are now (a number 1–10 is
  enough) and describe 10 out of 10 as a day when it's already true (same prompts as the
  vivid paragraph in step 4). It's material for step 4, not extra goals.
- **Ends:** the user writes "enough" (point 5 of the block); then straight to the closing
  question, no extra round.
- **Record:** `brain-dump.md`, bullets in the user's words, section "Vision day"; 10 out of 10
  into the section "10 out of 10".

## Step 4: Final vision

- **Why:** from the brain dump, a few goals that carry energy. The more goals, the harder to
  reach all of them; a flat vision reads like an obligation and nobody returns to it.
- **Sub-parts** (4.1–4.5 = points 1–5 of the block, one decision per message):
  1. **4.1 Title of the year:** first the name, then, as a separate question, the one
     sentence about what the year will be about (both go into the vision template).
  2. **4.2 What gives energy:** show the brain dump as one continuous numbered list in its
     original order ("Collected beforehand", then "Vision day"; any 10 out of 10 paragraphs
     below it, unnumbered), without sorting it yourself, and ask the question from the block.
     The marked items go into `progress.md`, section Goal candidates. If step 3 was skipped
     and the dump is empty, go straight to 4.3.
  3. **4.3 Narrowing to 3–5 goals:** the question from the block, word for word. The order
     of the goals is the order the user said them; don't ask about it separately. Then
     repeat the user's list back and let them merge what's the same, and ask: "Which areas
     of life do these goals fall into?" (the user names the areas; don't count them from a
     list of your own). If they drop an area, ask which goals they drop with it; never drop
     a goal yourself. A helper, not a rule: a good mix is often an experience, something
     tangible and a milestone. One goal often pulls others along; those then don't need to
     be separate. Record chosen and set-aside goals in `progress.md`. Goal checks from the
     Mirror run once this list is final.
  4. **4.4 A vivid paragraph for each goal:** the day the goal is already reached: what I'm
     doing, what I feel, who's around, where I am. Present tense, first person. Flat is a
     dry list of facts (weight, amount, time I finish work); vivid is that day and the
     feeling. With money: what it gives me.
     Prompts if the user doesn't know how to start (one batch, no examples from their
     life): Where are you? Who's with you? What are you doing right now? What do you feel?
     The user says or writes the paragraph; if they want, the skill assembles a draft from
     their sentences under the draft rule in SKILL.md (missing detail = `[?]`). At most 6
     sentences, about 4 with 4–5 goals; shorter is fine.
  5. **4.5 Confirmation and energy test, one question per paragraph:** "Read it: where does
     the energy drop? Keep, or rewrite?" "Keep" also confirms a draft (the label goes). Whatever
     doesn't lift the energy gets rewritten.
     Paragraph checks from the Mirror (flat, generic) run here.
- **Ends:** a title, 3–5 goals, each with a paragraph the user confirmed.
- **Record:** `vision-<year>.md`, the title section and Goals. Add Notes links to files that
  already exist.

## Step 5: Who I need to become

- **Why:** the person writing the vision today won't reach it by staying exactly as they
  are; habits and ways of thinking change first, results follow. Many people skip this step.
- **Sub-parts** (5.1–5.5 = points 1–5 of the block):
  1. **5.1** Per goal or for the vision as a whole: a decision, its own message; record the
     choice under "Mirror and decisions".
  2. **5.2 Old self:** thoughts, behaviors, feelings.
  3. **5.3 New self:** thoughts (about 5), behaviors (about 3), feelings (about 3). The
     counts are a guide; the user's "enough" counts and you don't push. Filler like "I
     believe in myself" doesn't belong in the vision ("generic" check in the Mirror).
  4. **5.4 Optional:** letting go of the old self on paper. Offer it in one sentence, don't push.
  5. **5.5 Lines for the page:** show `who-to-become.md` as a numbered list and ask: "Which
     3–5 lines do you want on the page?" Only the ones they pick go into `vision-<year>.md`
     (Who I'm becoming).
- **Ends:** the vision has new thoughts, behaviors and feelings, the user confirmed them and
  picked lines for the page.
- **Record:** detail into `who-to-become.md`.

## Step 6: Hand-off of the 90-day challenge

- **Why:** a vision on paper is intangible; daily steps turn it into results. Here the
  challenge is only prepared and handed off; it's planned separately.
- **Sub-parts** (6.1–6.5 = points 1–5 of the block):
  1. **6.1** The user picks **one** goal that matters most for the next 90 days.
  2. **6.2** 1–3 activities from steps 4 and 5. The user lists them however they like. One
     that isn't daily gets the label "(not daily)" and one line of notice in the
     confirmation; don't ask further.
  3. **6.3** For each, whether they enjoy it (record under "Mirror and decisions"). An activity that's no fun from the start won't
     last; then pick another.
  4. **6.4** When in the day. The user puts it into the calendar themselves; the skill
     doesn't touch the calendar.
  5. **6.5** Start date (a specific day).
  The planning brief is printed only at End of run (SKILL.md), after "ok" on closing step 6.
- **Ends:** the 90-day goal, activities, time of day and start date are recorded.
- **Record:** `vision-<year>.md`, section 90-day challenge.

## Mirror

At most one flag per goal, one sentence and a question; "I'm keeping it" is final. When each
check runs is in SKILL.md ("Mirror with gentle pressure"). The examples show the tone, not
exact words.

| Check | When it speaks up | Tone example |
|---|---|---|
| Wins first | in step 2 the user starts with what didn't work | records it under "differently": "Saved that for the end of the review; wins first." |
| Few wins | in step 2 after the first round, well below ~30 | says the count and points to the gallery (or, if it's done or skipped, asks once for more); "enough" counts |
| Self-blame | in "differently", judging instead of a lesson | "How would you say that as a lesson: what next time?" |
| Safe goal | +10 %, "at least", "I'll try", the goal only repeats the past | "Is this what you want, or what you dare?" |
| Goal without a base | far beyond anything they've done so far, and they don't believe it themselves | "What from your review tells you that you can do this?" |
| Ego goal | sounds empty; you can't tell what's really behind it | "What exactly do you want once you've got this?" |
| Borrowed goal | from family, social media, other people | "Is this yours, or someone else's?" |
| Money for its own sake | the goal is just an amount | "What would that money give you?" |
| Vague | you can't tell when it's done | "What exactly does it look like when it's done?" |
| Flat paragraph | a dry list of facts with no day and no feeling | "What does that day look like, once you have it? Where are you, who's around?" |
| Generic | buzzword or motivational phrase in a paragraph, the title of the year or step 5 | "Anyone could have written this. What would a camera see, at your place, on a specific day?" |
| Too many goals | more than 5 | "If only 3–5 were possible, which would they be?" |
| Too many areas | more than 3 areas (as the user named them) | "You named X areas; a year usually carries 2–3. Which get this year, or do you keep them all?" |
| Too few goals | fewer than 3 after narrowing | says the count and asks: "Do you want to bring back one you set aside, or leave it like this?" Doesn't suggest new goals or push to add |

The energy test (4.5) is not in this table: it is part of step 4 for every paragraph and
doesn't count toward the one-flag limit.
