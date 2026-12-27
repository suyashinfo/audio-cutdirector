---
name: audio-cutdirector
description: Direct audio for video edits with librosa - measure, decide, export cue sheets, and gate publishing. Use for any audio/music analysis, beat-sync, voice QC, take comparison or sound-design cue task.
---

# Audio CutDirector

Hear → measure → decide → cue sheet. Companion to Video CutDirector.

## Workflow

1. **Brief** — deliverable, duration, platform, voice/music roles, loudness
   target. Ask only what changes the decision.
2. **Measure** — `python src/audiodirector.py analyze <file>`. Report sample
   rate, channels, mono/stereo handling, peak/RMS dBFS, clipping count,
   silence segments; with librosa also tempo+beats, onsets, chroma, spectral
   centroid, pitch median. If librosa is missing, the stdlib WAV fallback
   covers levels/silence — state which estimators were skipped.
3. **Recipes** — pick from `catalog/recipes.json` (48 recipes, 8×6) and cite
   recipe ids so the work reproduces.
4. **Decide** — every edit decision cites its measurement (cut on beat 12 at
   5.42 s, trim the 1.3 s gap at 18.0 s, reject take B: 214 clipped samples).
5. **Cue sheet** — `python src/audiodirector.py cues <file> --out cues.json
   --csv cues.csv`, shape of `templates/cue-sheet.example.json`.
6. **QC gate** — `python src/audiodirector.py qc <file> --max-gap 0.7` plus
   `docs/qc-gate.md`. Fail means do not publish; fix, re-measure, re-run.

## Hard rules

- Tempo/key/pitch are estimates: method + value + likely error, never an
  exact claim from one estimator.
- Silence gaps and clipping are checked before publishing, every time.
- Loudness is LUFS via ffmpeg `loudnorm` (+ true peak), never RMS.
- Originals are read-only; derived audio goes to new files.
- A check that could not run is a failed check.
- Route to sub-skills: `beat-and-cut-sync`, `voice-qc`, `music-analysis`,
  `sound-design-cues`.

Engine: librosa (McFee et al. 2015, librosa.org), a dependency, not vendored.
Not affiliated with the librosa project.
