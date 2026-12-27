---
name: music-analysis
description: Analyse music structure, tempo, harmony and timbre with librosa to choose beds, plan sections and match tracks to an edit. Use when selecting music, mapping intro/verse/chorus structure, or checking whether two tracks cut together.
---

# Music analysis

## Workflow

1. Measure: `python src/audiodirector.py analyze track.mp3` (recipes:
   `tempo-and-beat-grid`, `chroma-profile`, `spectral-centroid`).
2. Map structure before editing: `section-segmentation`,
   `self-similarity-map`, `novelty-boundaries`. Merge methods with
   `boundary-confidence-merge`; lock agreed boundaries, audition the rest.
   Segment count is your choice — justify it from the brief.
3. Harmony: chroma (`chroma-profile`) + tonnetz (`tonnetz-motion`) show
   pitch-class energy and harmonic turns. Shortlist compatible beds and
   stingers from that evidence.
4. Timbre/brightness: `spectral-centroid`, `spectral-rolloff`,
   `mfcc-fingerprint` — will this bed fight the voice band or sound muffled
   next to the previous scene? (`voice-vs-bed-balance`.)
5. Compare candidates: `python src/audiodirector.py compare bed-a.mp3
   bed-b.mp3` (recipes: `tempo-key-compare`, `structure-compare`).
6. Hand Video CutDirector a section map with times (shape:
   `examples/music-structure.json`) so picture structure follows music
   structure.

## Hard rules

- Never claim an exact key from chroma alone. Chroma is pitch-class energy;
  relative major/minor share pitch classes, tuning offset smears it
  (`tuning-offset`), percussion pollutes it. Say "strongest pitch classes
  are X, Y, Z; consistent with …", with method.
- Tempo is an estimate; check the half/double octave before matching tracks.
- Pitch tracking is monophonic. Do not run `pyin` on a full mix and report a
  "melody" — separate first (`harmonic-percussive-split`) or skip it.
- State sample rate, mono mix, and which estimators ran or were skipped.
- Licensing is out of scope for measurement: a perfect analysis does not
  grant rights to use a track. Flag rights separately.
