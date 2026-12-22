# Level Up Champion skills

Claude Code skills I use every day, published as they are.

| skill | what it does |
| ----- | ------------ |
| [`grill-me`](grill-me/SKILL.md) | Interviews you about a plan until nothing is left unsaid, and saves every answer to a file as it goes. Facts are asked in batches, decisions one at a time with a recommended answer. You end up with a dated capture in `brainstorms/` and the decisions written into your project. |

## Install

Each folder is one skill. Copy it into your skills folder and Claude Code picks it up:

```sh
git clone https://github.com/level-up-champion/public-skills.git
cp -R public-skills/grill-me ~/.claude/skills/
```

To use it in one project only, copy it into that project's `.claude/skills/` instead.

Then start a new Claude Code session inside the project you want to work on and run:

```
/grill-me <topic>
```

Or just say "grill me on …".

## Credits

`grill-me` started from the idea and the name of Matt Pocock's `grill-me` skill. This version adds the capture file, batched fact questions and the branch map.

## License

MIT, see [LICENSE](LICENSE).
