# Recipe catalog

48 original recipes, 8 categories x 6. Machine-readable source: `catalog/recipes.json`.

## rhythm

### tempo-and-beat-grid — Tempo and beat grid

- Answers: What tempo and beat times should cuts snap to?
- API: `librosa.beat.beat_track`
- Inputs: mono mix, sr · Outputs: tempo BPM estimate + beat times · Cost: medium
- Agent decision: Place cut markers on beats; halve/double-check against the felt pulse
- Pitfalls: Octave errors (half/double tempo) are common; rubato or sparse intros mislead

### onset-map — Onset map

- Answers: Where do new sounds actually start?
- API: `librosa.onset.onset_detect`, `librosa.onset.onset_strength`
- Inputs: mono mix, sr · Outputs: onset times + strength envelope · Cost: fast
- Agent decision: Cut, flash or pop text on strong onsets, not every onset
- Pitfalls: Reverb tails and legato lines blur onsets; threshold choice changes the count

### tempo-stability — Tempo stability over time

- Answers: Does the tempo drift, rush or drag across the track?
- API: `librosa.feature.tempo`
- Inputs: onset envelope over time · Outputs: local tempo curve · Cost: medium
- Agent decision: Decide whether one fixed grid works or the edit must follow the performance
- Pitfalls: Window size trades responsiveness against noise; short clips give jumpy curves

### pulse-clarity — Pulse clarity (PLP)

- Answers: How clear is the underlying pulse, section by section?
- API: `librosa.beat.plp`
- Inputs: onset envelope · Outputs: predominant local pulse curve · Cost: medium
- Agent decision: Use beat-synced cuts only where pulse clarity is high; cut on phrases elsewhere
- Pitfalls: Ambient or drone material has no pulse to find; do not force a grid

### multi-band-onsets — Multi-band onsets

- Answers: Which frequency band carries the hits (kick vs hats vs voice)?
- API: `librosa.onset.onset_strength_multi`
- Inputs: mono mix, sr · Outputs: per-band onset strength · Cost: medium
- Agent decision: Sync picture hits to the band the viewer feels, usually low band for impact
- Pitfalls: Band edges are defaults, not tuned to the mix; inspect before trusting

### beat-interval-stats — Beat interval statistics

- Answers: How regular are the beats; where are the surprises?
- API: `librosa.beat.beat_track`
- Inputs: beat times · Outputs: interval mean/spread, outlier beats · Cost: fast
- Agent decision: Flag fills, stops and pickups as deliberate edit points
- Pitfalls: One wrong beat creates two fake outliers; verify outliers by ear

## pitch-harmony

### pitch-track-pyin — Pitch track (pYIN)

- Answers: What is the sung/spoken pitch contour and median?
- API: `librosa.pyin`
- Inputs: mono mix, fmin/fmax for the voice or instrument · Outputs: f0 per frame, voiced flag, probability · Cost: heavy
- Agent decision: Judge take quality, find flat/sharp phrases, plan pitch-safe music beds
- Pitfalls: Polyphonic mixes break monophonic pitch trackers; octave jumps occur

### pitch-track-yin-fast — Pitch track (YIN, fast)

- Answers: Quick pitch estimate for long files?
- API: `librosa.yin`
- Inputs: mono mix, fmin/fmax · Outputs: f0 per frame · Cost: medium
- Agent decision: Triage many takes cheaply, then confirm finalists with pYIN
- Pitfalls: No voicing confidence; silence and noise still return numbers

### chroma-profile — Chroma profile

- Answers: Which pitch classes dominate the harmony?
- API: `librosa.feature.chroma_cqt`
- Inputs: mono mix, sr · Outputs: 12 pitch-class energies over time · Cost: medium
- Agent decision: Shortlist compatible music beds and stingers; never declare a key from this alone
- Pitfalls: Percussion and tuning offset smear chroma; relative major/minor share pitch classes

### tonnetz-motion — Tonnetz motion

- Answers: How does the harmony move, and where does it turn?
- API: `librosa.feature.tonnetz`
- Inputs: chroma features · Outputs: tonal centroid trajectory · Cost: fast
- Agent decision: Put scene changes on harmonic turns, not mid-chord
- Pitfalls: Derived from chroma, so it inherits chroma errors; smooth before reading

### tuning-offset — Tuning offset

- Answers: Is the recording tuned to A440 or off-pitch?
- API: `librosa.estimate_tuning`
- Inputs: mono mix, sr · Outputs: deviation in fractions of a bin · Cost: medium
- Agent decision: Correct chroma/pitch reading, or flag a source that will clash with a bed
- Pitfalls: Needs pitched content; noise or drums give meaningless values

### spectrogram-pitch-peaks — Spectrogram pitch peaks

- Answers: Which harmonics are present at a moment?
- API: `librosa.piptrack`
- Inputs: magnitude spectrogram · Outputs: pitch + magnitude matrices · Cost: medium
- Agent decision: Diagnose hum, whine or a dominant resonance before EQ decisions
- Pitfalls: Peak picking on dense mixes returns many candidates; rank by magnitude

## timbre-spectrum

### spectral-centroid — Spectral centroid (brightness)

- Answers: How bright or dark does it sound over time?
- API: `librosa.feature.spectral_centroid`
- Inputs: mono mix, sr · Outputs: centroid Hz over time · Cost: fast
- Agent decision: Match voice/music brightness across cuts; spot muffled takes
- Pitfalls: A loud hi-hat can dominate; compare like-for-like sections

### spectral-bandwidth — Spectral bandwidth

- Answers: How wide is the spectrum around its centre?
- API: `librosa.feature.spectral_bandwidth`
- Inputs: mono mix, sr · Outputs: bandwidth Hz over time · Cost: fast
- Agent decision: Tell narrow phone-like audio from full-range audio
- Pitfalls: Sensitive to noise floor; gate silence before averaging

### spectral-rolloff — Spectral rolloff

- Answers: Where does the energy effectively end?
- API: `librosa.feature.spectral_rolloff`
- Inputs: mono mix, sr · Outputs: rolloff Hz over time · Cost: fast
- Agent decision: Decide if a source needs air, or will fight the voice band
- Pitfalls: The rolloff percentile is a convention; state it in the report

### mfcc-fingerprint — MFCC fingerprint

- Answers: What is the timbral fingerprint for matching takes?
- API: `librosa.feature.mfcc`
- Inputs: mono mix, sr · Outputs: MFCC coefficients over time · Cost: medium
- Agent decision: Group same-speaker/same-room takes; detect a take recorded elsewhere
- Pitfalls: MFCCs encode channel and mic too; that is the point, and the trap

### spectral-contrast — Spectral contrast

- Answers: How peaky versus flat is the spectrum per band?
- API: `librosa.feature.spectral_contrast`
- Inputs: mono mix, sr · Outputs: contrast per sub-band over time · Cost: medium
- Agent decision: Spot over-compressed or lifeless sections before mastering choices
- Pitfalls: Compare within one recording first; absolute values travel poorly

### zero-crossing-rate — Zero-crossing rate

- Answers: How noisy or fricative is the signal?
- API: `librosa.feature.zero_crossing_rate`
- Inputs: mono mix · Outputs: ZCR over time · Cost: fast
- Agent decision: Find hiss, sibilance bursts and noisy edits
- Pitfalls: Voiced speech and noise can overlap; use with RMS, not alone

## voice-qc

### silence-gap-scan — Silence gap scan

- Answers: Where are the dead-air gaps, and how long?
- API: `librosa.effects.split`
- Inputs: mono mix, top_db threshold · Outputs: non-silent intervals; gaps are the complement · Cost: fast
- Agent decision: Fail or trim any internal gap over the publish limit (default 0.7 s)
- Pitfalls: Threshold choice moves edges; breaths may count as sound or silence

### head-tail-trim-points — Head/tail trim points

- Answers: How much silence pads the start and end?
- API: `librosa.effects.trim`
- Inputs: mono mix, top_db threshold · Outputs: trimmed audio + interval · Cost: fast
- Agent decision: Trim pads so the hook starts on the first frame
- Pitfalls: Quiet intros and fade-ins get eaten; audition the trim point

### voice-level-profile — Voice level profile

- Answers: Is the voice level steady, too quiet, or shouting?
- API: `librosa.feature.rms`, `librosa.amplitude_to_db`
- Inputs: mono mix · Outputs: RMS dBFS over time · Cost: fast
- Agent decision: Flag too-quiet takes and level jumps between joined takes
- Pitfalls: RMS is not LUFS; final loudness belongs to ffmpeg loudnorm

### clipping-and-peak-scan — Clipping and peak scan

- Answers: Does any sample hit full scale?
- API: `librosa.amplitude_to_db`
- Inputs: mono mix (and per channel if stereo) · Outputs: peak dBFS, clipped sample count · Cost: fast
- Agent decision: Reject or repair clipped takes before any other polish
- Pitfalls: A mono mix can hide one clipped channel; check channels separately

### voice-pitch-stability — Voice pitch stability

- Answers: Does the delivery sound flat, strained or natural?
- API: `librosa.pyin`
- Inputs: voice track, voice fmin/fmax · Outputs: f0 contour, voiced ratio, median · Cost: heavy
- Agent decision: Re-record flat reads; keep expressive takes for hooks
- Pitfalls: Creak and whisper break pitch tracking; check voiced ratio first

### noise-floor-flatness — Noise floor and flatness

- Answers: How noisy is the room between phrases?
- API: `librosa.feature.spectral_flatness`, `librosa.feature.rms`
- Inputs: quiet segments · Outputs: flatness + RMS of gaps · Cost: fast
- Agent decision: Decide denoise, re-record, or accept room tone as texture
- Pitfalls: Flatness near 1 means noise-like; music beds also score high

## structure-segmentation

### section-segmentation — Section segmentation

- Answers: Where do intro/verse/chorus-like sections change?
- API: `librosa.segment.agglomerative`
- Inputs: chroma or MFCC features · Outputs: segment boundaries · Cost: medium
- Agent decision: Chapter the edit and place title cards on real section changes
- Pitfalls: Segment count is a choice, not a discovery; justify it from the brief

### self-similarity-map — Self-similarity map

- Answers: Which parts repeat, and where is the odd one out?
- API: `librosa.segment.recurrence_matrix`
- Inputs: feature sequence · Outputs: recurrence matrix · Cost: medium
- Agent decision: Find repeated hooks to reuse; spot a section that never returns
- Pitfalls: Feature choice decides what counts as similar; state it

### harmonic-percussive-split — Harmonic/percussive split

- Answers: What is melody/harmony versus hits and drums?
- API: `librosa.effects.hpss`
- Inputs: mono mix or spectrogram · Outputs: harmonic + percussive components · Cost: medium
- Agent decision: Analyse or duck one layer; check if voice sits in harmonic part
- Pitfalls: Sustained synths and legato strings blur the split

### novelty-boundaries — Novelty boundaries

- Answers: Where does the texture suddenly change?
- API: `librosa.onset.onset_strength`
- Inputs: mono mix, sr · Outputs: novelty curve peaks · Cost: fast
- Agent decision: Candidate cut points that respect musical phrasing
- Pitfalls: Every drum fill is novel; rank peaks and keep only structural ones

### path-enhanced-similarity — Path-enhanced similarity

- Answers: Can the repetition structure be cleaned up for reading?
- API: `librosa.segment.path_enhance`
- Inputs: recurrence matrix · Outputs: enhanced recurrence matrix · Cost: medium
- Agent decision: Read form (ABAB) reliably enough to plan a trailer structure
- Pitfalls: Enhancement can invent tidy structure; cross-check with boundaries

### boundary-confidence-merge — Boundary confidence merge

- Answers: Which boundaries agree across methods?
- API: `librosa.segment.agglomerative`, `librosa.onset.onset_strength`
- Inputs: two boundary lists · Outputs: agreed vs single-method boundaries · Cost: fast
- Agent decision: Lock agreed boundaries; audition single-method ones
- Pitfalls: Agreement is not proof; both methods can share a bias

## mix-loudness

### loudness-proxy-rms — Loudness proxy (RMS, not LUFS)

- Answers: Roughly how loud is each section?
- API: `librosa.feature.rms`, `librosa.power_to_db`
- Inputs: mono mix · Outputs: RMS/power dB over time · Cost: fast
- Agent decision: Balance sections before the real LUFS pass
- Pitfalls: Never report RMS as LUFS; publish loudness via ffmpeg loudnorm

### dynamic-range-profile — Dynamic range profile

- Answers: How squashed or lively is the mix?
- API: `librosa.feature.rms`
- Inputs: mono mix · Outputs: percentile spread of RMS dB · Cost: fast
- Agent decision: Choose compression or leave dynamics for cinema-style edits
- Pitfalls: Silence inflates range; measure over non-silent frames only

### voice-vs-bed-balance — Voice versus bed balance

- Answers: Does music mask the voice band?
- API: `librosa.stft`, `librosa.feature.spectral_centroid`
- Inputs: voice stem + bed stem if available · Outputs: band energy comparison · Cost: medium
- Agent decision: Duck or EQ the bed where it fights the voice
- Pitfalls: Without stems this is inference; label it as such

### stereo-width-check — Stereo width check

- Answers: Is the mix wide, mono, or phase-risky?
- API: `librosa.load`
- Inputs: stereo file (mono=False) · Outputs: channel correlation, mid/side energy · Cost: fast
- Agent decision: Warn before a wide mix collapses on phone speakers
- Pitfalls: librosa.load mono=True destroys this; load channels explicitly

### spectral-masking-scan — Spectral masking scan

- Answers: Which frequencies pile up and muddy the mix?
- API: `librosa.stft`, `librosa.magphase`
- Inputs: mono mix · Outputs: magnitude spectrogram summary · Cost: medium
- Agent decision: Pick EQ cuts from evidence, not habit
- Pitfalls: A spectrogram shows energy, not perception; confirm by ear

### true-peak-headroom-note — True-peak headroom note

- Answers: How close is the peak to the ceiling?
- API: `librosa.amplitude_to_db`
- Inputs: mono mix and per channel · Outputs: peak dBFS, headroom · Cost: fast
- Agent decision: Leave headroom for encoding; flag inter-sample peak risk
- Pitfalls: Sample peak is not true peak; measure true peak in the loudnorm pass

## edit-cues

### beat-cut-cue-sheet — Beat-cut cue sheet

- Answers: Give the editor exact cut times on the beat.
- API: `librosa.beat.beat_track`
- Inputs: music track · Outputs: beat markers JSON/CSV · Cost: medium
- Agent decision: Import markers; cut picture on beats, hold on downbeats
- Pitfalls: Confirm tempo octave before exporting a full cue sheet

### onset-pop-cues — Onset pop cues

- Answers: Where should text pop or a graphic land?
- API: `librosa.onset.onset_detect`
- Inputs: voice or music track · Outputs: ranked onset markers · Cost: fast
- Agent decision: Sync pop text and sound effects to real attacks
- Pitfalls: Too many markers fatigue viewers; rank and thin them

### silence-trim-cues — Silence trim cues

- Answers: Which gaps should be tightened, and to what length?
- API: `librosa.effects.split`
- Inputs: voice track · Outputs: gap list with keep/trim targets · Cost: fast
- Agent decision: Tighten dead air while keeping natural breaths
- Pitfalls: Over-tightening sounds robotic; keep a minimum breath gap

### section-title-cues — Section title cues

- Answers: Where do chapter/title cards belong?
- API: `librosa.segment.agglomerative`
- Inputs: music or long voice track · Outputs: section boundary markers · Cost: medium
- Agent decision: Place titles on structure, not on a timer
- Pitfalls: Boundaries are estimates; nudge to the nearest phrase start

### harmonic-turn-cues — Harmonic turn cues

- Answers: Where does the harmony turn for a scene change?
- API: `librosa.feature.chroma_cqt`, `librosa.feature.tonnetz`
- Inputs: music track · Outputs: chroma/tonnetz change markers · Cost: medium
- Agent decision: Cut scenes on harmonic turns for a felt rightness
- Pitfalls: Slow harmonic rhythm gives few cues; do not invent more

### drop-and-impact-cues — Drop and impact cues

- Answers: Where is the drop, hit or reveal moment?
- API: `librosa.onset.onset_strength`, `librosa.feature.rms`
- Inputs: music track · Outputs: energy jump markers · Cost: fast
- Agent decision: Build the trailer/reveal around the strongest jump
- Pitfalls: Loudest is not always the drop; check structure context

## comparison

### take-to-take-dtw — Take-to-take alignment (DTW)

- Answers: How do two takes line up in time?
- API: `librosa.sequence.dtw`
- Inputs: MFCC or chroma of both takes · Outputs: warping path, alignment cost · Cost: heavy
- Agent decision: Pick the take that matches the approved timing; sync multicam audio
- Pitfalls: DTW always finds a path; cost and slope tell you if it means anything

### cross-similarity — Cross-similarity

- Answers: Which parts of A appear in B?
- API: `librosa.segment.cross_similarity`
- Inputs: features of both files · Outputs: cross-similarity matrix · Cost: medium
- Agent decision: Check a remix/edit kept the hook; find reused sections
- Pitfalls: Feature and normalisation choices dominate the picture

### tempo-key-compare — Tempo and harmony compare

- Answers: Will these two tracks cut together?
- API: `librosa.beat.beat_track`, `librosa.feature.chroma_cqt`
- Inputs: both music tracks · Outputs: tempo + chroma side by side · Cost: medium
- Agent decision: Shortlist beds that match the edit tempo and harmony
- Pitfalls: Estimates on both sides; a match is a shortlist, not a guarantee

### timbre-distance — Timbre distance

- Answers: Do these takes sound like the same room and mic?
- API: `librosa.feature.mfcc`
- Inputs: both voice takes · Outputs: MFCC mean distance · Cost: medium
- Agent decision: Reject the take recorded in a different space
- Pitfalls: Content differences inflate distance; compare similar phrases

### level-and-silence-compare — Level and silence compare

- Answers: Which version is cleaner and better levelled?
- API: `librosa.feature.rms`, `librosa.effects.split`
- Inputs: both versions · Outputs: peak/RMS/gap table with deltas · Cost: fast
- Agent decision: Choose the publish version on evidence
- Pitfalls: Louder often wins blind tests; level-match before judging quality

### structure-compare — Structure compare

- Answers: Did the edit preserve the original form?
- API: `librosa.segment.agglomerative`
- Inputs: both versions · Outputs: boundary lists side by side · Cost: medium
- Agent decision: Verify a shortened edit still lands its sections
- Pitfalls: Different durations need normalised time before comparing
