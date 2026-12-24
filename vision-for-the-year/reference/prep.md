# Prep mode (a day or two before the vision day)

Goal: the user arrives on the vision day prepared and settled, not straight from a working
day at the laptop. The skill only prints the checklist and creates the files; it books
nothing, messages no one and doesn't touch the calendar (the user does that).

The root works as in the main run (SKILL.md, Start point 2): from `vision-root.txt` (asked
once if missing), or with `--out <path>` the folder is `<path>/<year>/`.

## What the skill does

**First run** (no `progress.md` in the year folder yet):

1. Creates the year folder, inside it `progress.md` (Status `prep`, Year folder; **no** `## Day`
   section, that is added when the main run starts) and `brain-dump.md` with the section
   "Collected beforehand" (templates in `output.md`). Overwrites nothing that exists.
2. Asks about the schedule (1 / 2 / 3 days, default 2) and the dates of the vision days, as
   a message of its own, and ends the turn.
3. After the answer: records the schedule in `progress.md`, then prints the checklist below,
   briefly, as bullets.
4. Ends with: "Whenever something comes to mind for the brain dump, tell me
   (`/vision-for-the-year prep`) and I'll add it to Collected beforehand." With `--out`, give
   the command including `--out <path>`, otherwise later prep would land in the usual vision folder.

**Later prep runs:** don't print the checklist again. If the message already contains items,
record them right away (each with a date) and confirm with the count; otherwise say "Go
ahead, I'll add it to Collected beforehand."

## Checklist

- **Time:** about 5 hours in total, by default over 2 days; don't leave it to the last minute
- **Calendar:** block the vision days, no calls or meetings (you do this)
- **People:** let them know you'll be away and off the phone (you write to them; the skill doesn't)
- **Place:** decide where; somewhere pleasant and quiet
- **Music and drinks:** a playlist and a favorite drink (no alcohol; you'll want a clear head)
- **Gallery:** know where the photos of the whole past year are (step 2 goes through them)
- **Brain dump beforehand:** from now on, note down whatever comes to mind or inspires you
- **Reward:** pick in advance what you'll treat yourself to at the end of each vision day
- **Morning of day 1:** longer quiet time than usual, a walk without the phone, only then the skill
- **Between steps:** a break away from screens (a walk, a stretch, some quiet)
