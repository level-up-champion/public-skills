# Output: file templates in the year folder

Every file starts with the header from Settings. `<today>` = today's date `YYYY-MM-DD`.
Only the user's words go into the templates; text in `<…>` is a slot for them, not content
to invent. An empty section stays empty with the note `(nothing yet)`; don't fill it.
Translate headings into the user's language; keep file names. A step's file is created when
its step starts (brain dump already in prep), with Status `in progress`; it becomes `done`
when its step is ticked. Exception: `vision-<year>.md` becomes `done` at End of run.
Lines starting with `←` in the templates below are notes for you, not file content.
When the user talks freely (SKILL.md, Facts in batches), the step's file also gets a
`## Unsorted` section; it disappears once sorting is confirmed.

## `vision-<year>.md`: the vision page

At most ~50 lines on screen, a goal paragraph at most 6 sentences (about 4 with 4–5 goals).
Read daily; detail belongs in the notes. Status becomes `done` at End of run.

```markdown
# Vision <year>

- Added: <today>
- Updated: <today>
- Status: in progress (step N) | done

## <year>: <title>

<one sentence about what the year is about>

## Goals

**<goal 1>**
<vivid paragraph: present tense, first person, a specific day>
(draft, unconfirmed)
← the label stays only until the user confirms or rewrites the draft

**<goal 2>**
<…>

## Who I'm becoming

- <3–5 lines the user picked from who-to-become.md, verbatim, in the person they used>

## 90-day challenge

- **Goal:** <one goal>
- **Activities and time of day:**
  - <activity, when> (an activity that isn't daily gets the label "(not daily)")
- **Start:** <date>
- **Plan:** (add a link yourself once you have a plan)

## Notes

- links only to files that exist; add each one when its file is created:
  [Summary](summary-<year>.md), [Review <year-1>](review-<year-1>.md),
  [Brain dump](brain-dump.md), [Who to become](who-to-become.md), [Progress](progress.md)
```

## `summary-<year>.md`: final summary (after step 6)

The whole process in one place: vision on top, the notes briefly below. Assembled only from
the year's files, in their words; nothing new, no selections or groupings of your own. Where
"briefly" would mean choosing for the user, write a count and a link instead. Leave out a
skipped step (and its section). Printed in full in the chat.

```markdown
# Vision <year>: summary

- Added: <today>
- Updated: <today>
- Status: done

## Vision <year>

<content of vision-<year>.md from "## <year>: <title>" through "## 90-day challenge" inclusive,
 unchanged, only headings one level down (`###`); no header, no "## Notes", and no "Plan" line
 while it still has no link>

## Review <year-1>

- **Name of the year:** <name from the review>
- **Wins, experiences, moments, gallery:** <count> items → [Review <year-1>](review-<year-1>.md)
- **What I'd do differently:**
  - <points verbatim from the review>

## Brain dump

- <count> items → [Brain dump](brain-dump.md)
- **Goal candidates:** <marked items from progress.md, section Goal candidates>
- **10 out of 10:** <area: now N/10> (only if it was done)

## Who to become

- **Old self:**
  - Thoughts / Behaviors / Feelings: <points verbatim from who-to-become.md, keeping the three groups>
- **New thoughts / behaviors / feelings:** <points verbatim, keeping the three groups; per goal with subheadings if the user went that way>

## Steps

- [x] 1 Pause … [x] 6 90-day challenge (mark skipped ones "skipped")
- Done: <date of the day of the last step>
```

## `vision-<year>.html`: designed page (only on the user's "yes")

Created next to the markdown in the year folder; changes nothing else. **The look is free**
(everyone can have it made their own way); **the principles below hold for any look**. The
page must not overwhelm: clean, genuinely beautiful and enjoyable; one look and the user
**feels the vision**, sees the steps, and gets **positive energy** from it. It must not be dull.

**Principles**

1. **The vision is the core.** On top and largest: the title of the year and the goals with their vivid
   paragraphs, below them who I'm becoming and the 90-day challenge. Steps 1–6 as a quiet
   strip with a done marker, notes as quiet links at the bottom. The vision is on the first
   screen, because that's why the page gets opened.
2. **Words unchanged.** Content only from `summary-<year>.md` (fallback `vision-<year>.md`); no
   new sentences, quotes or motivational phrases. A vision written by an AI carries no energy.
3. **One strong motif, not decoration.** One element the page is remembered by (e.g. a sunrise
   over a hill), the rest calm. More ornaments overwhelm; none is dull.
4. **Calm for reading.** Lines up to ~65 characters, generous spacing, at most two typefaces
   (headings, text), system fonts. Colors in CSS variables, light and dark mode, good contrast.
5. **Motion only gently.** At most one entrance animation; with `prefers-reduced-motion` only
   a fade.
6. **One file, no network.** No external fonts, scripts or images; CSS inline. Notes are
   plain relative links to the `.md` files next to the page.
7. **Mobile and desktop.** On a narrow screen nothing overflows.

**How to build it**

- With a frontend/design skill if one is available; look per Settings (`HTML look`),
  otherwise your own look following the principles.
- Page header in an HTML comment: Added, Updated, source (`summary-<year>.md`).
- **Check:** if a browser or headless browser is already available, take screenshots at about
  1440 px and 500 px wide, after the entrance animation has finished (wait a moment, or
  emulate reduced motion). The vision fits the first screen, nothing overflows, the page is
  neither dull nor crowded. Save screenshots in the year folder (`vision-<year>-1440.png`,
  `vision-<year>-500.png`), since they show vision content. If no browser is available, skip
  the check, say so, and give the file path. Never install anything for this.
- Show the user the file path (and the screenshot path, if one was made); change the look
  only on their request.

## `review-<year-1>.md`

```markdown
# Review <year-1>

- Added / Updated / Status

## Name of the year

<name>

## Wins

- <item>

## Experiences

- <item>

## Moments

- <item>

## From the gallery

- <what the user saw> (or `(skipped)`)

## What I'd do differently

- <lesson>
```

## `brain-dump.md`

```markdown
# Brain dump <year>

- Added / Updated / Status

## Collected beforehand

- <item> (<date>)

## Vision day

- <item>

## 10 out of 10

(only if the user wanted it; otherwise leave the section out)

**<area>:** now <number>/10
<paragraph, what 10 out of 10 looks like, in the user's words>
```

## `who-to-become.md`

```markdown
# Who I need to become (<year>)

- Added / Updated / Status

## Old self

### Thoughts

- <thoughts that don't fit the vision>

### Behaviors

- <behaviors that don't fit the vision>

### Feelings

- <feelings that don't fit the vision>

## New thoughts
## New behaviors
## New feelings
```

When the user goes goal by goal, each New section has subheadings `### <goal>`.

## `progress.md`

Run state. Resuming works from it even in a fresh session with no context, so it's always
current (written after every message, before every closing question and after the user's
"ok"). A step is ticked only after "ok". Item counts don't go here; they're counted from the
files.

```markdown
# Progress, vision <year>

- Added / Updated
- Status: prep | running | done
- Language: <the user's language, e.g. Czech>
- Year folder: <absolute path to the year folder>
- Continue with: `/vision-for-the-year <year> --out <parent of the year folder>` (only if `--out` was used)
- Schedule: 2 days — Day 1 <date> steps 1–3 | Day 2 <date> steps 4–6
  (dates as the user said them; write `?` if unsure, New day replaces it with the real one —
  a New day is detected from `## Day N`, not from the schedule, so `?` doesn't break resuming)
- Step: <N> <name>; sub-part: <e.g. 2.3 gallery, Jan–Apr done> | <N> (not started) | done
- Points done: <block points of the current step, e.g. 2.1 ✓, 2.2 ✓> (in step 3 just "block shown")
- Categories: <separately | freely + suggested sorting> (asked once per run, only when the user mixes them)
- Last question (waiting for an answer): <text> | closing step <N> | HTML page | –

## Steps

- [ ] 1 Pause and arrive
- [ ] 2 Review
- [ ] 3 Brain dump
- [ ] 4 Final vision
- [ ] 5 Who I need to become
- [ ] 6 90-day challenge

## Day 1 (<date>)
← added when the main run starts, never in prep

- Arriving: <how the day started>
- Reward for the end of the day: <what the user picked>

## Goal candidates (step 4)

- Marked in the brain dump: <items>
- Chosen: <3–5>; set aside: <…>
- Areas (named by the user): <…>

## Mirror and decisions

- <date> step N: flag "<…>" → user: <keeping / rewrote / dropped>
- <date> paragraph <goal>: draft → user: <confirmed / rewrote>
- <date> HTML page: user <yes / no>
```

## Planning brief for the 90-day challenge (end of run, printed only)

Always assembled fresh from `vision-<year>.md`, saved nowhere. The user pastes it into
whatever they plan with (a new chat, a planning skill, a notebook).

```text
Help me plan a 90-day challenge: <90-day goal>

From my vision for <year>: <absolute path to vision-<year>.md> (the paragraph for this goal is there)
- Goal for the first 90 days: <goal>
- Activities and time of day: <…, with the label "(not daily)" where it applies>
- Start: <date>
The vision is done and the goal comes from it; ask only about what's missing for the plan.
```
