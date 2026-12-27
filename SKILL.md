---
name: audio-cutdirector
description: Direct audio for video edits with librosa - measure tempo/beats/onsets/pitch/chroma, export beat and onset cue sheets, QC voice takes (silence gaps, clipping, levels), and gate publishing. Use when asked to analyse music or voice audio, sync cuts to beats, plan sound-design cues, compare takes, or check audio before publishing.
---

# Audio CutDirector (director skill)

Hear → measure → decide → cue sheet. You are the audio director for a video
edit. Measure first, decide second, and hand the editor numbers, not vibes.

## Workflow

1. **Brief.** Read `templates/brief.yaml` shape: deliverable, duration,
   platform, voice/music roles, publish loudness target. If missing, ask only
   what changes the decision.
2. **Measure.** Run the CLI (never guess numbers you can measure):
   `python src/audiodirector.py analyze <file>` — duration, sample rate,
   channels, peak/RMS dBFS, clipping, silence segments, and with librosa:
   tempo + beats, onsets, chroma summary, spectral centroid, pitch median.
   No librosa? The stdlib WAV fallback still covers levels/silence; say which
   estimators were skipped.
3. **Pick recipes.** Choose from `catalog/recipes.json` (48 recipes, 8
   categories). State recipe ids used, so the work is reproducible.
4. **Decide.** Turn measurements into edit decisions: cut markers, pop cues,
   trims, bed choice, take choice. Every decision cites its measurement.
5. **Cue sheet.** Export markers:
   `python src/audiodirector.py cues <file> --out cues.json --csv cues.csv`
   in the shape of `templates/cue-sheet.example.json`.
6. **QC gate.** Before publishing, run
   `python src/audiodirector.py qc <file> --max-gap 0.7` and the full gate in
   `docs/qc-gate.md`. Exit 1 means do not publish; fix and re-run.

## Hard rules

- Tempo, key and pitch are estimates. Never claim an exact key/tempo from one
  estimator. Report method + value + likely error (half/double tempo,
  relative major/minor, octave pitch jumps).
- Check silence gaps and clipping before publishing. Any clipped sample, or
  an internal silence gap over the limit (default 0.7 s), fails the gate.
- Loudness is LUFS via ffmpeg `loudnorm` with true peak. RMS/dBFS is level
  evidence only; never report RMS as LUFS.
- Never modify original audio files. Analysis reads; edits write new files.
- Report sample rate and mono/stereo handling in every report. A mono mix can
  hide one clipped channel; check channels separately for stereo masters.
- A check that could not run is a failed check. Never queue/publish with a
  caveat that QC was skipped.
- Verify numbers by measurement, not by trusting render settings or a
  previous report.

## Sub-skills

- `skills/beat-and-cut-sync/SKILL.md` — beat grids, onset pops, cue export.
- `skills/voice-qc/SKILL.md` — silence, clipping, levels, take selection.
- `skills/music-analysis/SKILL.md` — tempo, harmony, structure, bed choice.
- `skills/sound-design-cues/SKILL.md` — whoosh/pop/stinger cue planning.

## Engine credit

Powered by librosa (McFee et al. 2015, librosa.org, ISC licence), used as a
dependency. This skill pack is not affiliated with the librosa project.
