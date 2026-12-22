---
name: transcribe
description: Accurate transcript of audio or video (MP3, M4A, WAV, MP4, MOV…) to text, locally on a Mac with Whisper large-v3 — nothing leaves the computer. Two models make raw transcripts, automatic checks find gaps and invented text, then Claude fixes the transcript from the context and from materials for the same recording. Use when the user says "transcribe", "make a transcript", "turn this audio / video into text", "what is said in this recording", or invokes /transcribe.
argument-hint: "[file | help] [--single | --fast] [--lang xx] [--out-lang en|cs]"
---

# Transcribe — accurate local transcript

## Charter

**Goal:** Make the most accurate text transcript of an audio or video file. Accuracy comes before speed.

**Non-goals:**
- Summaries, notes, or turning the transcript into another form. That is a separate request after the transcript.
- Rewriting spoken language into written style.

**Guardrails:**
- The audio stays on the Mac, because recordings are often private. This is the default and preferred way, not an absolute ban. After the model download from Hugging Face, the skill does not use the network. When a cloud service would suit a recording better, I may suggest it. Then I must say **separately and clearly** that the audio will leave the computer, where it goes and to whom, what happens to it there and why it is worth it. I continue only after the user explicitly agrees for that one recording. The consent does not cover other recordings, because each one can contain something different.
- Raw transcripts are never deleted or overwritten by the fixed version. They show what the models heard, and every fix can be checked against them.
- Fix only where the error is clear from the context or from comparing two transcripts. Where I am not sure, I mark `[?]`, because an invented "fixed" word is worse than a visibly uncertain one.

## Help

On `/transcribe help`, print this and stop:

| Command | What it does |
|---|---|
| `/transcribe <file>` | Two independent transcripts (large-v3 + turbo) in ~10 min parts, automatic checks, then Claude compares both and writes a fixed transcript next to the source. A crashed run continues from the last finished part. |
| `/transcribe <file> --single` | Only one large-v3 transcript, no second opinion. About a third faster. |
| `/transcribe <file> --fast` | Only turbo. The fastest, but leaves out more. Text comes early; a later default run reuses the saved turbo parts and only adds large-v3. |
| `/transcribe <file> --lang de` | The recording is in another language than English (any Whisper language code). |
| `/transcribe <file> --out-lang cs` | Output language: file names, headings and messages in English (`en`, default) or Czech (`cs`). Not the same as `--lang`, which is the language of the recording. |
| `transcribe <file>` in a terminal | Only raw transcripts and differences, no Claude. Options `--single`, `--fast`, `--lang`, `--out-lang`, `--prompt "names, terms"`. `--inputs` and `--join` are for fixing in parts (step 5). |

The skill asks only when it is not clear which file to transcribe.

## Setup

- Needs a Mac with Apple Silicon. The `transcribe` command in `~/.local/bin` runs [transcribe.py](transcribe.py) in the environment `~/.local/share/transcribe/venv`. The environment has mlx-whisper and its own ffmpeg, so Homebrew is not needed.
- The models are in `~/.cache/huggingface/hub/`. Large-v3 is about 3 GB, turbo about 1.6 GB.
- When `command -v transcribe` finds nothing or the command fails on import, run [install.sh](install.sh). It is safe to run again.
- The default language of the recording and of the output is `DEFAULT_LANG` at the top of `transcribe.py` (`en`). Change it there if you almost always transcribe in another language. The output can be English or Czech; another output language can be added as a new block in `STRINGS`.

## Steps

1. **Find the file.** Take it from the argument, else from the folder. When the folder has several recordings and it is not clear which one, ask.
2. **Collect terms and subtitles.** Look in the same folder for materials for the same recording: PDF, MD or notes. Take out names, product names and technical terms. The list is for the fix in step 5; do not give it to the model. A model prompt affects only the first 30 s of a part, can add a doubled word, and even with the right names in the prompt the model still gets them wrong. For a recording over ~60 min, write the list and the context (who speaks, about what) to `<work folder>/fix/terms.md` for the agents in step 5. When subtitles are next to the recording (`.vtt`, `.srt`, `– subtitles.md`), they are a third source for step 5. They are usually weaker than Whisper, but wrong in other places, so they help decide a dispute between the two transcripts.
3. **Start the transcription in the background,** because it takes tens of minutes:
   ```sh
   transcribe "<file>"
   ```
   Tell the user the time estimate from the table below and wait for the notification. Only one transcription runs at a time: when another one runs (also from another session), the script prints "waiting for another transcription to finish" and waits. Count the estimate from the end of that run. When the Mac gets hot or runs out of memory, the script slows down or waits by itself and says so in one line. When the user wants the text now, run `--fast` and the default run later. Do the fix (step 5) only after the default run, so it is not paid twice. The script cuts the recording in pauses into parts of ~10 min and does not send silence longer than 20 s to the model, because Whisper invents text in silence. Output goes to `transcribe-work/` next to the source:
   - `<name> – raw.md` is the main large-v3 transcript with "Part N" headings and a section "To check".
   - `<name> – second opinion.md` is the turbo transcript.
   - `<name> – differences.md` lists where the transcripts differ, large differences separately.
   - A hidden `.<name>.<model>.<language>.json` saves each finished part. When a run crashes, the next one continues from the first unfinished part. `--rerun` ignores the cache.
4. **Go through the automatic findings.** The section "To check" has windows where the audio has speech but the transcript has few words. There the model probably left out a piece or replaced it with invented text. The other way round: windows of silence where the transcript still has words, which is text invented in silence. Also repeated sentences and skipped silence. Check a repeated sentence in the second opinion and the subtitles, because a live speaker often repeats on purpose. For skipped silence, check from the text around it that no quiet speech is missing. Large differences in the differences file show the same thing from the other side. For each such place, find out whether the text is missing in the main or in the second transcript.
5. **Fix the transcript** into `<name> – transcript.md` next to the source, by the rules in [fixing.md](fixing.md). Start from the main transcript, add from the second opinion and the subtitles, mark uncertain places `[?]`.
   For a recording longer than about 60 minutes, split the fix between subagents, about 3 parts per agent. A transcript of 1.5 h has ~15,000 words and does not fit in one output.
   - `transcribe "<file>" --inputs` prepares in `transcribe-work/fix/` one file per agent with only its parts from all sources and the findings from its time range. The agent does not have to read whole transcripts. Groups can be set by hand, for example `--inputs 1-4,5-7`. When subtitles are shifted against the recording (for example the published video has an added intro), the script aligns them and writes the shift to the output and to the subtitles heading, so the agent does not get subtitles from another place.
   - Agent brief: "Fix parts A–B of the transcript by the rules in `<skill folder>/fixing.md`. Context and terms: `<…>/fix/terms.md`. Inputs: `<…>/fix/input-A-B.md`. Write the result to `<…>/fix/fixed-A-B.md`."
   - `transcribe "<file>" --join` puts the parts together into `<name> – transcript.md`. It does not overwrite an existing transcript, and it reports missing parts or a wrong number of time marks.
   Before starting the agents, tell the user the estimated token cost, roughly 100k+ tokens per agent (3–4 parts, with subtitles).
6. **Report the result:** the path to the fixed transcript, the length of the recording, the processing time, the number of automatic findings, the number of fixes and uncertain places, and the tokens used for the fix.

## Tested settings

The main transcript uses large-v3 **without conditioning on previous text** and **without the silence filter** (`hallucination_silence_threshold`). The second opinion uses turbo, also without conditioning.

Five settings were compared on a short sample of a talk:

- Conditioning on previous text invented words and doubled sentences. It is also not deterministic, so the same setting gave a different error each time.
- The silence filter threw away real speech and was the slowest.
- Turbo left out half a sentence that large-v3 had.
- Large-v3 without both had no missing or invented text.

A check by model confidence did not catch these errors, because a hallucination has high confidence. So the script measures the speech rate against the loudness of the audio and looks for repeated sentences. Both were tested by simulation: on a clean transcript they report nothing, and they find a piece that was deliberately cut out.

The second opinion uses a different model, because two models make errors in different places. Where one leaves something out, the other usually has the text, and the differences file points to that place.

## Time estimate (Apple M series)

| Mode | Speed | 40 min recording | 1.5 h recording |
|---|---|---|---|
| default (large-v3 + turbo) | ~0.45× length | ~18 min | ~40 min |
| `--single` (large-v3) | ~0.3× length | ~12 min | ~27 min |
| `--fast` (turbo) | ~0.12× length | ~5 min | ~11 min |

Rough numbers from one Apple Silicon Mac; yours will differ. Skipped silence makes it shorter; slowing down because of heat makes it up to ~2× longer.

## Notes

- mlx-whisper has no beam search; decoding is greedy with a temperature fallback. Accuracy therefore comes from the second opinion, the checks and the fix in step 5, not from decoder settings.
- Sentences like "Subtitles by…" or "Thank you for watching!" are a known Whisper hallucination in silence. The script always removes subtitle credits. End-of-video phrases ("Thank you for watching", "subscribe") go only where the audio is silent, because speakers often really say them. Where there is speech, they stay in the text. Both are listed in "To check".
- After the models are downloaded, the script sets `HF_HUB_OFFLINE=1`, else the library would ask Hugging Face for a new model version on every run.
- For a recording in another language than the default, add `--lang de` or similar. Without it the model guesses the language from the first 30 seconds and gets mixed recordings wrong.
