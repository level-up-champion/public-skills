---
name: grill-me
description: Interview the user relentlessly about a plan, design, or topic, checkpointing every answer to a brainstorm file so nothing is lost. Starts with a batched context sweep, then a visible map of branches, then one-question-at-a-time decisions. Use when the user wants to stress-test a plan, get grilled on a design, run a brainstorm or discovery session, extract what's in their head into a doc, or says "grill me". Not for a pain, a vague idea without a plan yet, or a goal that is still fuzzy: those need defining first. `/grill-me <topic> <branch>` resumes one branch of an existing capture file in a fresh chat.
argument-hint: "<topic> [branch]"
---

# Grill Me

Interview the user about every aspect of the topic until you reach shared understanding. The real goal is to **extract what's in their head into a durable, organized markdown file** so nothing is lost as context fills up.

The session has two kinds of questions, and the whole method hangs on telling them apart:

- **Sweep questions: dump what's already in their head.** Facts, constraints, preferences, what exists, what's out. The user answers without stopping to think. These are asked **in batches**.
- **Decision questions: settle what's not in their head yet.** The user has to stop and decide. These are asked **one at a time, each with a recommended answer**, because the value is in the deliberation, not the speed.

Rule of thumb: **decisions one by one, facts in batches.** Never "one question at a time" as a blanket rule. Every round costs the same thinking time whether it carries one question or twelve, so fewer rounds is the only way to be fast.

## Modes

| Command | What it does |
|---|---|
| `/grill-me <topic>` | The standard grill: sweep, branch map, decisions. Assumes the goal is known and stress-tests the plan. |
| `/grill-me <topic> <branch>` | Resumes one branch of an existing capture in a fresh chat. |

## The capture file is the whole point

Long interviews fill up context. If you hold answers only in your head, you will eventually misremember, conflate, or drop something. So you **checkpoint to disk after every user message**. The file, not your context, is the source of truth. Never make the user ask you to save progress.

## Setup (before the first question)

0. **Route first.** If the user brings a pain or a vague idea with no plan to stress-test yet, say so in one sentence: this skill stress-tests a plan, so the problem needs defining first (with a problem-solving skill, if one is installed). If they have a plan but can't say in one sentence what the project is supposed to achieve, recommend pinning the goal down first, because a plan can't be judged against a goal that moves. If they stay, carry on and note the soft goal as an open flag.
1. **Create the capture file** at `brainstorms/{YYYY-MM-DD}-{topic-slug}.md` (create `brainstorms/` if missing). Every capture lives here, one predictable home regardless of topic. Do NOT scatter captures into project folders. A polished deliverable produced later (plan, spec, map) may move into a `projects/` folder; the raw capture stays in `brainstorms/`.
   - Get today's date with `date +%F` if you don't already know it.
   - If `brainstorms/README.md` is missing, create it from the skeleton in "The capture is a journal" below, in the language of the project's docs (or the language the user writes in). Add a row for this capture with status *in progress*.
2. **Write the header immediately**: title, date, goal of the session, empty sections per the structure below.
3. If the topic has code, a doc, or a file, **read it first** and ask only what you can't infer from it.
4. **Tell the user where you're saving**, in one line. Then open the sweep.

## Phase 1: the sweep

Goal: collect context. Decide nothing.

**What belongs in the sweep.** A question passes both tests: (a) its wording does not depend on any answer you don't have yet, and (b) the user can answer it without deliberating, because they already know. Typical kinds (examples of the kind, not a checklist): who it's for, why now, what already exists, what is definitely out, hard constraints (time, money, tech, people), what "done" means, what they like and dislike about similar things. Derive the actual questions from the topic.

**Shape of a batch.** Numbered questions, one or two lines each, each followed by one line `Recommended: …` with your best inference from context. **No cap on batch size.** Ask as many as you need; the user answers as many as fit in one message and the rest roll into the next round.

**How the user answers.** Freely: by number, in prose, skipping around, one paragraph touching five questions at once. You map their answer onto the questions yourself.

**Unanswered questions.** At the top of the next round, list them in one line: "No answer on 3, 7, 9: taking the recommended answer unless you say otherwise." Record them in the file marked `(accepted recommendation)` so they can be revisited. Don't re-ask, don't stall.

**Further sweep rounds.** The next round carries follow-ups on anything vague plus new fact-type questions the previous answers opened up. Still batched.

**When the sweep ends.** When you can write the map: name the branches the session will walk and say in one sentence per branch what has to be decided there. If you can't, run another batch. Backstop: after the third round write the map regardless, putting the missing context into the branches as open items.

## The map: the visible boundary

After the sweep, write the `## Branch map` section into the file and show it to the user in chat.

- Each branch: name, one sentence on what gets decided there, status (`pending` / `done` / `skipped`).
- Order by dependency: branches others depend on come first.
- The user may reorder, strike, or add branches. Phase 2 starts only after they say go. This is how they know the sweep is over.

## Phase 2: decisions, branch by branch

This is the classic grill: one question, one recommendation, resolve dependencies upstream first.

- **One question at a time, each with a recommended answer.** The user confirms, corrects, or redirects. Settle the upstream decision before the ones that depend on it.
- **Batch escape hatch.** If several upcoming questions in a branch are fact-type (they'd pass the sweep tests), ask them as a batch. The rule is "decisions one by one, facts in batches", never "after the sweep, only one at a time".
- **Branch end.** When a branch is exhausted, mark it `done` in the map, write two or three lines summarizing its decisions, and move to the next branch per the map. "Skip this one" sets `skipped` with a one-line reason.
- **User can't answer.** Capture a flag with the right owner and move on. Don't stall.
- **If a question can be answered by exploring the codebase or reading a doc**, do that instead of asking.
- **A branch in a fresh chat.** Because the file is the source of truth, `/grill-me <topic> <branch>` resumes one branch in a clean chat: find the capture file, read it, note what's already done, and grill only that branch. Optional, not required. Small branches finish in the main chat.

## The checkpoint rule (non-negotiable)

After EVERY user message, BEFORE you ask anything else:
- Write everything from that message into the capture file. In the sweep that is one write covering every answered question in the batch; in phase 2 it is one write per answer. The invariant is the same either way: **anything the user has said is on disk before the next question is asked.**
- Each entry: the question, what was captured (in their words where the wording matters), flags (open item -> owner), and `(accepted recommendation)` where applicable.
- If a later answer changes an earlier entry, correct the earlier entry in place. Don't leave a contradiction in the file.
- Update the running summary and the branch map statuses as you go.

## The capture is a journal, not living documentation

A capture records how a decision was reached on a given day. It goes stale the moment the
work starts, and that is fine, as long as nobody reads it as the current truth. Three rules
keep that safe:

- **Decisions are written where they apply.** Product rules go to the project's `CLAUDE.md`
  (or equivalent), deferred ideas to its backlog, architecture decisions to its decisions
  folder if it has one. The capture keeps the *why* and the Q&A; the live documents keep the *what*.
  Duplication between them is intended: one is history, the other is the rule.
- **After the session the capture is frozen**, except for one status line under the
  `Date:` header (see below). Never "refresh" an old summary to match the code; never split
  captures into "applied" and "still thinking" folders. Both break links and go stale again.
- **`brainstorms/README.md` is the only index**: one row per capture with topic, status
  (*in progress* / *closed* / *implemented*) and where the outcome went (file, commit).
  It is updated when a capture opens, when it closes, and when its outcome ships.

Status line, inserted as the first line after `Date:` once the session closes:

```
> **Status as of {date}: closed.** Decisions → {file}; deferred → {backlog file}. The summary below is a snapshot and is not kept current. Index: [`README.md`](README.md).
```

When the outcome ships, whoever ships it changes the line to *implemented* and adds the
commit. README skeleton (translate to the project's docs language):

```
# Brainstorms

Dated grill-me captures. A journal, not living documentation: after a session the file is
frozen except for its status line. What still applies lives elsewhere: product decisions in
`CLAUDE.md`, deferred ideas in the backlog, shipped work in the code.

Rule: a new decision is written where it applies. The capture is only the trace of how it
came about. Keep that rule and a stale capture does no harm, because nobody builds from it.

| capture | topic | status | where the outcome went |
| ------- | ----- | ------ | ---------------------- |

- New capture = new row, status *in progress*.
- On close: status line into the capture header, row updated. The summary is never rewritten.
- Stale paths in old captures are left alone.
```

## Capture file structure

```
# {Topic}: Brainstorm / Discovery Notes
Date: {date} · Goal: {one line}
> **Status as of {date}: in progress.** Index: [`README.md`](README.md).

## Summary / key decisions
(running synthesis, updated as you go)

## Branch map
1. {branch} — {what gets decided} — pending | done | skipped
...

## Q&A log

### Sweep
#### S1 — {topic}
- Asked: {question}
- Captured: {facts, in their words where it matters} | (accepted recommendation)
- Flags: {open item -> owner}
...

### Branch: {name}
#### B1.1 — {topic}
- Asked / Captured / Flags as above
...

## Open flags (pending input)
- {item} -> {who can answer}
```

## At the end

- Offer the completeness backstop: "anything we haven't touched?"
- Read the whole capture file for contradictions and gaps and reconcile them.
- **Move the decisions out**: write what was decided into the documents where it applies
  (project `CLAUDE.md`, backlog, decisions). Then set the capture's status line to *closed*
  with those links and update the row in `brainstorms/README.md`. A capture whose decisions
  live only inside it is not finished.
- **Update the project's next steps.** Turn what the decisions require and every open flag
  into `- [ ]` checkboxes in the project's next-steps list (usually a
  `## Next steps` section in its `CLAUDE.md` or equivalent), ordered by dependency, each
  with its owner. Tick what the session closed. No list yet → create it. Show the list (or
  its next block) in the recap. A grill that decides things but leaves no to-do is not
  finished.
- Give a short recap: what's captured, what's still flagged, where the decisions went, the
  suggested next step.
