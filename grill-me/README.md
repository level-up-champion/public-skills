# grill-me

Got a head full of ideas about one thing? Get grilled.

`grill-me` is a skill for Claude Code. Claude interviews you about your plan, helps you
decide what's still open, and saves your answers to a file as you go.

## When to use it

| Your situation | Type |
| --- | --- |
| You're starting a project, an app or a website | `/grill-me my new website` |
| You want to pin down an offer or a business idea | `/grill-me my coaching offer` |
| Something big is coming: a wedding, a move, a long trip | `/grill-me our wedding in June` |
| You have a plan and suspect it has holes | `/grill-me my plan to go freelance` |

## When to skip it

- **Quick questions and small tasks.** Just ask Claude. This is a long interview.
- **"Something is wrong but I don't know what."** Work out the problem or the goal first,
  then come back with a plan.

## What it looks like

A made-up example, shortened:

```text
You:     /grill-me moving to a new flat

Claude:  1. What's your monthly budget?
            Recommended: about what you pay now.
         2. Who's moving?
            Recommended: just you.
         3. What's definitely out?
            Recommended: a longer commute.

You:     A bit more than now is fine. My partner's coming too.

Claude:  No answer on 3: taking the recommended answer unless you say otherwise.

         What's left to decide:
         1. Area: where to search
         2. Moving day: movers or friends
         Change anything, or say go.

You:     go

Claude:  A bigger flat further out, or a smaller one near work?
         Recommended: near work, since a longer commute is out.
```

Facts come in batches and you can answer in any order. Decisions come one at a time.

## What you end up with

- A dated file in a `brainstorms/` folder with your answers, decisions and open questions.
- Your decisions and next steps written into your project's own files, such as
  `CLAUDE.md`. Look those changes over when you finish.

## Install

On a Mac or Linux, paste this into a terminal. It downloads the skills and copies this one
to where Claude Code looks for them.

**If you already have a skill called `grill-me`, this overwrites it.**

```sh
git clone https://github.com/level-up-champion/public-skills.git
mkdir -p ~/.claude/skills
cp -R public-skills/grill-me ~/.claude/skills/
```

## Start

Open a new Claude Code session in the folder where you want the notes and type `/grill-me`
with your topic. Pick something real that you have to decide anyway.

You can stop at any point. To pick up one part later, run `/grill-me <topic> <part>` in the
same folder.

## Credits

The idea and the name come from Matt Pocock's `grill-me` skill. This version adds the saved
file, the batched fact questions and the map of what's left to decide.
