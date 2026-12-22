# Rules for fixing a transcript

Claude fixes the raw transcript by these rules, and so does a subagent that got a part of a long recording (SKILL.md, step 5). The context of the recording (who speaks, about what, a list of terms) is in the brief or in `transcribe-work/fix/terms.md`.

## Sources

- **A) main transcript** (large-v3): the starting point.
- **B) second opinion** (turbo): leaves out and gets wrong other places than A.
- **C) differences A vs. B**: a large difference (6+ words) usually means that one model left out or invented a piece.
- **D) automatic findings** ("To check"): few words for the speech, words in silence, repeats, skipped silence.
- **E) subtitles**, when there are some: the weakest source, but wrong in other places than Whisper, so they decide disputes.

## Rules

- Where A left something out (∅ in the large differences, a "few words for the speech" finding) and B or the subtitles have it, add it.
- Replace clearly invented text in A (a loop "... ... ...", "Subtitles by…", "Thank you." in silence) with text from B or the subtitles, or remove it and list it under Fixes.
- For small differences, choose the reading that makes sense in the context. The subtitles can decide a dispute. When both readings make sense, keep A.
- Fix clearly misheard words also where both models agree.
- Make names and terms consistent with the list of terms. A name from the list wins even over the subtitles, because the subtitles are the weakest source and can turn a correct name into a wrong one.
- Check a "repeated sentence" finding in B and in the subtitles. A live speaker often repeats on purpose, so remove the doubling only when neither B nor the subtitles have it.
- Fix punctuation and capital letters where they change the meaning of the sentence.
- Leave the spoken style alone, including repeats, filler words and colloquial forms. This is a transcript, not an article.
- Mark an uncertain place with `[?]` and keep the original wording, for example `"up to 1%" [?]`. An invented "fixed" word is worse than a visibly uncertain one.
- Keep the paragraph time marks `**[mm:ss]**` and the headings `## Part N (…)` exactly as they are. The marks let you find the place in the recording, and `--join` uses them to check that nothing is missing.

## Output

**A whole transcript at once** goes to `<name> – transcript.md` next to the source: the fixed text, and at the end a section `## Fixes` (important changes, not every comma) and `## Uncertain spots` (with times).

**A part from a subagent** goes to `transcribe-work/fix/fixed-A-B.md` next to the inputs, in this shape, because `transcribe --join` puts it together by the headings:

```
## Part N (…)

**[mm:ss]** …fixed text…

… (all parts A–B) …

### Fixes (parts A–B)
- [mm:ss] "original" → "fixed" (reason: B / subtitles / context)

### Uncertain spots (parts A–B)
- [mm:ss] "wording" — why uncertain
```

Apart from its own file, the subagent writes or edits nothing, and it does not put the transcript text in its answer, only a short summary: the number of fixes and uncertain spots, added missing passages with times, verdicts on the findings and anything strange. It does not use the network; it does not need it.
