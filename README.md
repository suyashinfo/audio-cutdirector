# Audio CutDirector

**Hear → measure → decide → cue sheet.**

An audio/music analysis skill pack for AI coding agents (Claude Code, Codex,
Cursor, Muse, and any agent that reads `SKILL.md` / `AGENTS.md`), powered by
[librosa](https://librosa.org). Companion to Video CutDirector: Video decides
what the picture does, Audio decides where the cuts, pops and cues land — and
whether the sound is fit to publish.

Instead of "this track feels like 120 BPM in G major", an agent using this
pack measures, states its evidence and uncertainty, exports editor-ready cue
markers, and runs a hard QC gate before anything ships.

## What's inside

- **48 original analysis recipes** in 8 categories × 6 — rhythm,
  pitch-harmony, timbre-spectrum, voice-qc, structure-segmentation,
  mix-loudness, edit-cues, comparison. Machine-readable in
  [`catalog/recipes.json`](catalog/recipes.json), browsable in the
  [catalog site](docs/index.html), readable in
  [`docs/recipe-catalog.md`](docs/recipe-catalog.md).
- **5 agent skills** in [`skills/`](skills/): `audio-cutdirector` (director),
  `beat-and-cut-sync`, `voice-qc`, `music-analysis`, `sound-design-cues`.
- **A CLI**, [`src/audiodirector.py`](src/audiodirector.py): `analyze`,
  `cues`, `qc`, `compare`. Uses librosa when installed; falls back to a
  pure-stdlib WAV engine (peak/RMS/clipping/silence/energy onsets) so QC runs
  anywhere with zero installs.
- **Templates and examples**: brief, cue sheet, QC report, beat-sync cues,
  voice-QC report, music structure map.
- **A publish QC gate** ([`docs/qc-gate.md`](docs/qc-gate.md)): clipping,
  silence gaps, levels, head/tail pads — fail loud, never pass a check that
  did not run.

## Install the engine

```bash
pip install librosa          # full analysis engine
# or, from a clone:
pip install -r requirements.txt
pip install .                # optional: provides the `audiodirector` command
```

No librosa? The CLI still runs on PCM WAV files with the stdlib fallback and
tells you exactly which estimators were skipped.

## Install the skills into your agent

Exact copy paths per agent are in [`docs/agent-install.md`](docs/agent-install.md).
Short version:

| Agent | Where the skills go |
|---|---|
| Claude Code | `~/.claude/skills/<skill-name>/SKILL.md` (or project `.claude/skills/`) |
| Codex | repo root `AGENTS.md`, plus `skills/` kept in the repo |
| Cursor | `.cursor/rules/` rule pointing at `skills/`, plus `AGENTS.md` |
| Muse | `~/workspace/custom-skills/<skill-name>/SKILL.md` |
| Generic | Point the agent at `SKILL.md` + `catalog/recipes.json` |

## Quickstart

```bash
# 1. Measure a track (tempo/beats/onsets/chroma/pitch + levels/silence)
python src/audiodirector.py analyze music.mp3

# 2. Export cut markers for the video editor (JSON + CSV)
python src/audiodirector.py cues music.mp3 --out cues.json --csv cues.csv

# 3. Gate a voice take before publishing (exit 1 = do not publish)
python src/audiodirector.py qc voice.wav --max-gap 0.7

# 4. Compare two takes/versions side by side
python src/audiodirector.py compare take-a.wav take-b.wav
```

Then ask your agent, with the skills installed:

> "Use Audio CutDirector: analyse `music.mp3`, give me a beat cue sheet for a
> 36-second product promo, and QC `voice.wav` before I publish."

## Hard rules the skills enforce

- Tempo, key and pitch are **estimates**. Never claim an exact key/tempo from
  one estimator; report the method, the value, and the likely error
  (half/double tempo, relative major/minor).
- Check **silence gaps and clipping before publishing**. A gap over the limit
  or any clipped sample fails the gate.
- **Loudness is LUFS** (ffmpeg `loudnorm`, with true peak), not RMS. RMS/dBFS
  numbers here are level evidence, not a loudness verdict.
- **Originals are never modified.** Analysis reads; edits write new files.
- Always report **sample rate and mono/stereo handling**. A mono mix can hide
  one clipped channel; stereo checks load channels explicitly.
- A check that could not run is a **failed** check, never a silent pass.

## Limitations

- librosa estimators assume reasonably clean, mostly monophonic or
  clearly-structured audio. Dense polyphonic mixes, rubato performance,
  heavy reverb and noisy field recordings degrade tempo, pitch and chroma.
- Pitch tracking (`pyin`/`yin`) is monophonic: one voice or instrument.
- Chroma shows pitch-class energy; it does not by itself prove a key.
- The stdlib fallback reads PCM WAV only and estimates onsets from energy
  rises — a hint for cue placement, not a beat tracker.

## About librosa (credit where due)

This project is built **on** librosa; it does not vendor or copy librosa code
or documentation. librosa is a Python library for audio and music analysis,
developed by Brian McFee and contributors, released under the ISC licence.

> McFee, B., Raffel, C., Liang, D., Ellis, D. P. W., McVicar, M.,
> Battenberg, E., & Nieto, O. (2015). *librosa: Audio and Music Signal
> Analysis in Python.* Proceedings of the 14th Python in Science Conference.

Project site: <https://librosa.org> · Source: <https://github.com/librosa/librosa>

**Audio CutDirector is an independent project and is not affiliated with,
endorsed by, or sponsored by the librosa project or its authors.**

## Licence

MIT for the code, skills, catalog and docs in this repository (see
[`LICENSE`](LICENSE)). librosa itself remains under its own ISC licence.

## Repository notes

No `.gitignore` is shipped (browser-upload friendly). If you clone and work
locally, ignore at least: `__pycache__/`, `*.pyc`, `.venv/`, `build/`,
`dist/`, `*.egg-info/`, and your own audio/cue exports.
