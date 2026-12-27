# Publish QC gate

Run on the **final rendered file**, not only the source take. A failed check
blocks publishing. A check that could not run also blocks publishing — fix
the checker or the file, never queue with a caveat.

```bash
python src/audiodirector.py qc final.wav --max-gap 0.7   # exit 1 = fail
ffmpeg -i final.wav -af loudnorm=print_format=json -f null -
```

## Checks and thresholds

| Check | Default | Why |
|---|---|---|
| Audio present | file exists, duration > 0 | Catches empty/missing renders |
| Clipping | 0 samples ≥ 0.999 full scale | Clipped audio is distorted even after turning down |
| Peak floor | ≥ −20 dBFS | Catches accidental near-silent exports |
| RMS floor | ≥ −40 dBFS | Catches too-quiet voice under a loud bed |
| Internal silence gaps | ≤ 0.7 s (Shorts/fast edits) | Dead air kills retention; 0.7 s is already a long pause on a phone |
| Head/tail silence | warn over 1.0 s | Hook must start on frame one; tail pads waste watch time |
| Loudness (ffmpeg) | platform target, e.g. −14 LUFS integrated, true peak ≤ −1 dBTP for social video | Platforms normalise; true peak prevents codec overshoot clipping |

Long-form narration may relax the gap limit to ~0.85 s at sentence
boundaries — state the relaxed limit in the report, do not silently widen
it. Music-only pieces are exempt from the gap rule only when the silence is
a deliberate musical stop, noted in the cue sheet.

## Loudness: LUFS, not RMS

RMS/dBFS from the CLI is level evidence. Publish loudness is integrated LUFS
plus true peak from ffmpeg `loudnorm` (EBU R128). Report both numbers and
the target. Never write "−14 RMS" or call RMS loudness.

## Voice gate (narrated video)

1. `qc` passes on the final render (gaps, clipping, levels, pads).
2. Transcript/number check against the script has passed (picture-side gate;
   audio QC does not prove the words are right).
3. Voice sits clearly over the bed (`voice-vs-bed-balance` recipe) on a
   phone speaker, not only headphones.
4. Sample rate and mono/stereo handling recorded; stereo channels checked
   separately for clipping.

## Music gate (promo/montage)

1. Tempo octave checked by ear before the cue sheet was exported.
2. Section boundaries agreed by two methods or auditioned.
3. No clipping introduced by effects/stingers in the mix.
4. LUFS/true-peak at target; stereo width survives mono phone playback
   (`stereo-width-check`).
5. Track licence/rights confirmed separately — measurement grants no rights.

## Reporting

Use `templates/qc-report.example.json` shape: verdict, per-check status and
detail, engine, sample rate, channels, limits used. "Pass" without the
numbers is not a report.
