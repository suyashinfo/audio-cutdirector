---
name: voice-qc
description: QC voiceover and talking-head audio before publishing - silence gaps, clipping, levels, head/tail pads, take selection. Use before queueing/publishing any narrated video, or when choosing between voice takes.
---

# Voice QC

## Workflow

1. Gate each take: `python src/audiodirector.py qc voice.wav --max-gap 0.7`
   (recipes: `silence-gap-scan`, `clipping-and-peak-scan`,
   `voice-level-profile`, `head-tail-trim-points`).
2. Read the checks, not just the verdict:
   - **Clipping:** any sample at full scale fails. Re-record or repair; do
     not just turn it down (the distortion stays).
   - **Silence gaps:** internal gaps over 0.7 s fail for Shorts/fast edits;
     long-form may allow up to ~0.85 s at sentence boundaries. Tighten dead
     air but keep natural breaths — over-tightened voice sounds robotic.
   - **Levels:** peak and RMS dBFS floors catch too-quiet takes. RMS is not
     LUFS; final loudness is ffmpeg `loudnorm` (see `docs/qc-gate.md`).
   - **Head/tail pads:** trim so the hook starts immediately; audition the
     trim point so a quiet first word is not eaten.
3. Compare takes: `python src/audiodirector.py compare a.wav b.wav`
   (recipes: `level-and-silence-compare`, `timbre-distance`,
   `voice-pitch-stability`). Level-match before judging quality — louder
   wins blind tests unfairly.
4. For joined takes, check level/timbre jumps at the joins; a take recorded
   in a different room shows up in MFCC distance and noise floor
   (`noise-floor-flatness`).
5. Re-run QC on the final rendered file, not only the source take. Encoding
   and mixing change peaks.

## Hard rules

- A check that could not run is a failed check. Never publish with a QC
  caveat.
- Check stereo channels separately; a mono mix can hide one clipped channel.
- Report sample rate and mono/stereo handling with every verdict.
- Originals untouched; trims/repairs are new files.
- Pitch readouts are estimates; judge flat/stiff delivery by contour and
  voiced ratio, not one median number.
