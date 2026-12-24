# Level Up Champion skills

Claude Code skills I use every day, published as they are.

| skill | what it does |
| ----- | ------------ |
| [`grill-me`](grill-me/SKILL.md) | Interviews you about a plan until nothing is left unsaid, and saves every answer to a file as it goes. Facts are asked in batches, decisions one at a time with a recommended answer. You end up with a dated capture in `brainstorms/` and the decisions written into your project. |
| [`vision-for-the-year`](vision-for-the-year/SKILL.md) | Walks you through writing a vision for the new year in six steps: pause, review the past year with wins first, dump every wish, narrow it to 3–5 goals with a vivid paragraph each, decide who you need to become, prepare a 90-day challenge. Your words only, saved as you go, can pause and resume the next day. You end up with one short vision page in a folder of your choice, and on request a designed HTML page. |
| [`transcribe`](transcribe/SKILL.md) | Accurate transcripts of audio and video, locally on a Mac with Whisper: the audio never leaves your computer. Two models transcribe independently, automatic checks flag gaps and invented text, then Claude fixes the transcript. Output in English or Czech (`--out-lang`). Needs a Mac with Apple Silicon. |

## Install

Each folder is one skill. Copy it into your skills folder and Claude Code picks it up:

```sh
git clone https://github.com/level-up-champion/public-skills.git
cp -R public-skills/grill-me ~/.claude/skills/
cp -R public-skills/transcribe ~/.claude/skills/
cp -R public-skills/vision-for-the-year ~/.claude/skills/
```

To use a skill in one project only, copy it into that project's `.claude/skills/` instead.

`transcribe` also needs a Mac with Apple Silicon, Python 3 and its own environment: `install.sh` creates a Python venv in `~/.local/share/transcribe/`, installs `mlx-whisper` and `imageio-ffmpeg` from PyPI into it and puts a `transcribe` command in `~/.local/bin` (no Homebrew, no sudo). After copying, run once:

```sh
sh ~/.claude/skills/transcribe/install.sh
```

If it says so, add `~/.local/bin` to your `PATH`.

The Whisper models (~3 GB and ~1.6 GB) download from Hugging Face on the first transcription; after that nothing goes online.

`grill-me` and `vision-for-the-year` need nothing else. On first use, `vision-for-the-year` asks where to keep your visions (it suggests `~/vision/`) and remembers it; the vision itself never goes into the skill folder, so updating the skill is safe.

Then start a new Claude Code session inside the project you want to work on and run:

```
/grill-me <topic>
/transcribe <file>
/vision-for-the-year prep
```

Or just say "grill me on …", "transcribe this recording" or "let's write my vision for next year".

## Credits

`grill-me` started from the idea and the name of Matt Pocock's `grill-me` skill. This version adds the capture file, batched fact questions and the branch map.

## License

MIT, see [LICENSE](LICENSE).
