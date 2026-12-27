# AGENTS.md — Audio CutDirector

For Codex, Cursor and other agents that read `AGENTS.md`. The full director
workflow is in `SKILL.md`; this file is the short contract.

## What this repo is

An audio/music analysis skill pack for video editing, powered by librosa
(dependency, ISC licence, McFee et al. 2015, librosa.org; not affiliated).
48 recipes in `catalog/recipes.json`, 5 skills in `skills/`, CLI in
`src/audiodirector.py` (`analyze`, `cues`, `qc`, `compare`).

## Rules for agents working here

- Measure before deciding: run the CLI or a named recipe; cite recipe ids and
  numbers in every recommendation.
- Tempo/key/pitch are estimates. Never state an exact key or tempo from one
  estimator; give method, value and likely error.
- Before any publish recommendation: silence-gap and clipping check must have
  run and passed (`python src/audiodirector.py qc <file>`, default max gap
  0.7 s). A check that could not run counts as failed.
- Loudness = LUFS via ffmpeg `loudnorm` (+ true peak). Never report RMS as
  LUFS.
- Never modify input audio. Write derived files to new paths.
- Report sample rate and mono/stereo handling; check stereo channels
  separately for clipping.
- Keep the repo browser-upload friendly: shallow folders, no binaries, no
  vendored librosa code or docs text, file count small.
- Tests: `python -m unittest discover -s tests -v` must pass with stdlib only
  (synthetic WAVs; librosa path is optional and guarded).
