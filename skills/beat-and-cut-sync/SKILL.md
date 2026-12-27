---
name: beat-and-cut-sync
description: Sync video cuts, text pops and graphics to music beats and onsets measured with librosa. Use when cutting a promo, Short, trailer or montage to a track, or exporting beat/onset markers for an editor.
---

# Beat and cut sync

## Workflow

1. Measure the track: `python src/audiodirector.py analyze music.mp3`
   (recipes: `tempo-and-beat-grid`, `onset-map`, `pulse-clarity`).
2. **Sanity-check the tempo octave.** If the estimate is ~60 or ~180 BPM for
   pop/EDM material, test double/half tempo against where a human taps.
   Never export a cue sheet on an unchecked octave.
3. Check pulse clarity per section. Beat-sync only where the pulse is clear;
   cut on phrases/onsets in intros, breakdowns and ambient passages.
4. Export markers: `python src/audiodirector.py cues music.mp3 --out
   cues.json --csv cues.csv` (recipes: `beat-cut-cue-sheet`,
   `onset-pop-cues`, `drop-and-impact-cues`).
5. Thin the markers. A cut or pop on every onset fatigues viewers: keep
   downbeats for scene cuts, strong onsets for pops, one impact cue for the
   reveal. For 9:16 Shorts, a visual change every ~0.5–1.5 s inside a scene
   and a scene change every ~2.5–3.5 s is a sane starting grid — then follow
   the music, not the grid.
6. Confirm by eye/ear on the rendered edit: markers are estimates, and a cut
   2 frames early feels wrong even when the number is "right".

## Hard rules

- Report tempo as an estimate with method and octave check, never as fact.
- State sample rate and that analysis used a mono mix.
- If librosa is unavailable, fallback onsets are energy-rise hints only;
  label them as such and do not claim a beat grid.
- Never modify the music file; markers live in the cue sheet.
