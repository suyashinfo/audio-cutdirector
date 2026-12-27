---
name: sound-design-cues
description: Plan sound-design cues (pops, whooshes, stingers, impacts, risers) against measured beats, onsets and section boundaries. Use when a video needs a cue sheet for effects synced to voice or music.
---

# Sound-design cues

## Workflow

1. Measure the anchor track first (voice or music):
   `python src/audiodirector.py cues anchor.wav --out cues.json --csv cues.csv`
   (recipes: `onset-pop-cues`, `beat-cut-cue-sheet`,
   `section-title-cues`, `harmonic-turn-cues`, `drop-and-impact-cues`).
2. Assign cue types by function, not decoration:
   - **Pop/click** on text/graphic entrances (strong onsets).
   - **Whoosh** on scene transitions (2–4 frames before the cut, landing on
     it).
   - **Stinger/impact** on the reveal or key number (the drop cue).
   - **Riser** into a section boundary, ending exactly on it.
   - **Room-tone/bed dip** under the hook line (`voice-vs-bed-balance`).
3. Write the cue sheet in `templates/cue-sheet.example.json` shape: time,
   kind, source measurement, asset, gain note. Every cue cites why it is
   there.
4. Thin ruthlessly. If everything pops, nothing pops. One cue family per
   scene, silence as a deliberate cue before the reveal.
5. After mixing, QC the render: `python src/audiodirector.py qc final.wav`
   and the loudness pass in `docs/qc-gate.md`. Effects are the usual cause
   of new clipping.

## Hard rules

- Cue times come from measurements (beats/onsets/boundaries), then get
  nudged by ear; state both when they differ.
- Keep originals untouched; cues and mixes are new files.
- Report sample rate/mono-stereo handling; check stereo width
  (`stereo-width-check`) before wide whooshes collapse on phone speakers.
- Loudness is LUFS via ffmpeg `loudnorm`, not RMS. Effects included.
- Only use sound assets you have rights to; analysis grants no rights.
