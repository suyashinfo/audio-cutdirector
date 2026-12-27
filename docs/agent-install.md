# Installing Audio CutDirector into your agent

First the engine (all agents):

```bash
pip install librosa        # full estimators; CLI also runs stdlib-only on WAV
git clone https://github.com/suyashinfo/audio-cutdirector
cd audio-cutdirector
python src/audiodirector.py --help
```

Then the skills, per agent. The 5 skills are `audio-cutdirector`,
`beat-and-cut-sync`, `voice-qc`, `music-analysis`, `sound-design-cues`, each
a folder containing one `SKILL.md`.

## Claude Code

Personal (all projects):

```bash
mkdir -p ~/.claude/skills
cp -R skills/audio-cutdirector skills/beat-and-cut-sync skills/voice-qc \
      skills/music-analysis skills/sound-design-cues ~/.claude/skills/
```

Project-only: copy the same folders into `<project>/.claude/skills/`.
Verify with `/skills` in Claude Code, then ask: "Use audio-cutdirector to QC
voice.wav before publishing." Keep this repo cloned nearby so the skill can
run `src/audiodirector.py` and read `catalog/recipes.json`; or copy `src/`
and `catalog/` alongside and adjust paths in your prompt.

## Codex

Codex reads `AGENTS.md` from the repo root. Either work inside a clone of
this repo (nothing to install), or copy `AGENTS.md` + `skills/` + `catalog/`
+ `src/` into your project root. Verify by asking Codex to list the recipes
in `catalog/recipes.json` and run `python src/audiodirector.py qc --help`.

## Cursor

Copy `AGENTS.md`, `skills/`, `catalog/` and `src/` into the project, and add
a rule at `.cursor/rules/audio-cutdirector.mdc`:

```md
---
description: Audio measurement, cue sheets and QC gate for video edits
alwaysApply: false
---
For audio/music analysis, beat-sync, voice QC or sound-design cues, follow
skills/audio-cutdirector/SKILL.md, pick recipes from catalog/recipes.json,
measure with src/audiodirector.py, and never publish past a failed QC gate.
Tempo/key/pitch are estimates; loudness is LUFS via ffmpeg loudnorm.
```

## Muse

Copy each skill folder into the custom-skills directory:

```bash
cp -R skills/* ~/workspace/custom-skills/
```

Muse picks up `~/workspace/custom-skills/<skill-name>/SKILL.md`. Keep the
repo at `~/workspace/audio-cutdirector` so paths in the skills resolve.

## Generic agents

Point the agent at root `SKILL.md` (director workflow) plus
`catalog/recipes.json`, and give it shell access to
`python src/audiodirector.py`. Any agent that can read markdown and run a CLI
can use the pack; `AGENTS.md` is the short contract.

## Verify the install (any agent)

```bash
python -m unittest discover -s tests -v     # stdlib-only, synthetic WAVs
python src/audiodirector.py analyze <some.wav>
python src/audiodirector.py qc <some.wav>    # exit 0 pass, 1 fail, 2 error
```

If `analyze` reports `engine: stdlib-wav-fallback`, librosa is not installed
in that Python — `pip install librosa` for tempo/chroma/pitch estimators.
