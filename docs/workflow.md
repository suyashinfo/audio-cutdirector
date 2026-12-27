# Workflow: hear → measure → decide → cue sheet

The loop every Audio CutDirector task runs, whether the agent is Claude Code,
Codex, Cursor, Muse or a human with the CLI.

## 1. Brief

Fill `templates/brief.yaml`: deliverable, duration, platform, what the voice
and music each do, loudness target, publish gate limits. Decisions without a
brief become taste arguments; a brief turns them into checks.

## 2. Measure

```bash
python src/audiodirector.py analyze <file>
```

You get duration, sample rate, channels, peak/RMS dBFS, clipping count and
silence segments always (stdlib WAV fallback if needed), plus librosa
estimators when installed: tempo + beat times, onsets, chroma summary,
spectral centroid, pitch median (pYIN). Each estimator is isolated — one
failure is reported, not fatal.

Record in the report: file, sample rate, channels, mono-mix note, engine
(`librosa` or `stdlib-wav-fallback`), and which estimators were skipped.

## 3. Pick recipes

Choose from `catalog/recipes.json` (48 recipes, 8 categories × 6). A recipe
is a decision procedure: question, librosa API, inputs, outputs, the agent
decision it drives, pitfalls, cost. Cite recipe ids in the report so another
agent can reproduce the run.

## 4. Decide

Convert measurements to edit decisions, each citing its evidence:

- Cut markers on beats (after the tempo-octave check).
- Pop cues on ranked strong onsets, thinned.
- Gap trims with a kept-breath minimum.
- Take/bed choice from `compare` deltas, level-matched.
- Section/title placement on agreed boundaries.

Tempo, key and pitch stay labelled as estimates with method and likely
error at this step — that is where overclaiming usually sneaks in.

## 5. Cue sheet

```bash
python src/audiodirector.py cues <file> --out cues.json --csv cues.csv
```

JSON for agents/editors that import markers, CSV for spreadsheets and NLE
marker import. Shape: `templates/cue-sheet.example.json`. Sound-design cues
add asset + gain notes per marker.

## 6. Render, then QC the render

Mix/render to a **new** file (originals are never modified), then:

```bash
python src/audiodirector.py qc <final> --max-gap 0.7
ffmpeg -i <final> -af loudnorm=print_format=json -f null -   # LUFS + true peak
```

Full thresholds and rationale: `docs/qc-gate.md`. A failed or un-run check
blocks publishing. Fix, re-render, re-run the whole gate — not only the
check that failed.

## Worked shapes

- `examples/beat-sync-cues.json` — promo beat cue sheet.
- `examples/voice-qc-report.json` — a failing-then-fixed voice gate report.
- `examples/music-structure.json` — section map handed to the picture edit.

All examples are labelled example data, not measurements of real files.
