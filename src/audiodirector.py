#!/usr/bin/env python3
"""Audio CutDirector CLI.

Hear -> measure -> decide -> cue sheet, for agents editing video.

Two engines, one interface:
  * librosa engine (preferred): tempo/beats, onsets, chroma, spectral
    centroid and pitch, when librosa is installed (pip install librosa).
  * stdlib WAV fallback: peak/RMS dBFS, clipping, silence segments and
    simple energy onsets for PCM WAV files, with no third-party packages,
    so QC still runs anywhere.

Input files are only read, never modified. Tempo, key and pitch outputs
are estimates from a single estimator; treat them as evidence, not fact.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import struct
import sys
import wave

__version__ = "0.1.0"

SILENCE_DBFS = -45.0
CLIP_THRESHOLD = 0.999


# ---------------------------------------------------------------- loading
def _load_wav_stdlib(path):
    """Return (mono_samples_list_float, sample_rate, channels) for PCM WAV."""
    with wave.open(path, "rb") as wf:
        channels = wf.getnchannels()
        width = wf.getsampwidth()
        sr = wf.getframerate()
        frames = wf.getnframes()
        raw = wf.readframes(frames)
    if width == 1:
        values = [(b - 128) / 128.0 for b in raw]
    elif width == 2:
        n = len(raw) // 2
        values = [v / 32768.0 for v in struct.unpack("<%dh" % n, raw[: n * 2])]
    elif width == 3:
        values = []
        for i in range(0, len(raw) - 2, 3):
            v = raw[i] | (raw[i + 1] << 8) | (raw[i + 2] << 16)
            if v >= 1 << 23:
                v -= 1 << 24
            values.append(v / 8388608.0)
    elif width == 4:
        n = len(raw) // 4
        values = [v / 2147483648.0 for v in struct.unpack("<%di" % n, raw[: n * 4])]
    else:
        raise ValueError("unsupported WAV sample width: %d bytes" % width)
    if channels > 1:
        mono = []
        for i in range(0, len(values) - channels + 1, channels):
            mono.append(sum(values[i : i + channels]) / channels)
        values = mono
    return values, sr, channels


def _try_librosa():
    try:
        import librosa  # noqa: F401
        import numpy  # noqa: F401

        return librosa
    except Exception:
        return None


def load_audio(path):
    """Load mono samples. Returns dict with samples, sr, channels, engine."""
    if not os.path.isfile(path):
        raise FileNotFoundError("no such file: %s" % path)
    librosa = _try_librosa()
    if librosa is not None:
        import numpy as np

        channels = None
        try:
            import soundfile as sf

            info = sf.info(path)
            channels = info.channels
        except Exception:
            channels = None
        y, sr = librosa.load(path, sr=None, mono=True)
        return {
            "samples": [float(v) for v in np.asarray(y).tolist()],
            "sample_rate": int(sr),
            "channels": channels if channels else 1,
            "channels_note": "from file header" if channels else "assumed mono mix",
            "engine": "librosa",
        }
    if path.lower().endswith(".wav"):
        samples, sr, channels = _load_wav_stdlib(path)
        return {
            "samples": samples,
            "sample_rate": sr,
            "channels": channels,
            "channels_note": "from WAV header; analysis uses mono mix",
            "engine": "stdlib-wav-fallback",
        }
    raise RuntimeError(
        "librosa is not installed, and the stdlib fallback only reads PCM WAV. "
        "Install the full engine with: pip install librosa  "
        "(or convert the file to WAV for basic peak/RMS/silence QC)."
    )


# ---------------------------------------------------------------- basics
def _dbfs(value):
    if value <= 0:
        return -120.0
    return round(20.0 * math.log10(value), 2)


def basic_stats(samples, sr):
    n = len(samples)
    if n == 0:
        return {
            "duration_s": 0.0, "peak_dbfs": -120.0, "rms_dbfs": -120.0,
            "clipping_samples": 0, "dc_offset": 0.0,
        }
    peak = max(abs(v) for v in samples)
    rms = math.sqrt(sum(v * v for v in samples) / n)
    return {
        "duration_s": round(n / float(sr), 3) if sr else 0.0,
        "peak_dbfs": _dbfs(peak),
        "rms_dbfs": _dbfs(rms),
        "clipping_samples": sum(1 for v in samples if abs(v) >= CLIP_THRESHOLD),
        "dc_offset": round(sum(samples) / n, 6),
    }


def silence_segments(samples, sr, threshold_dbfs=SILENCE_DBFS,
                     frame_ms=20, min_duration_s=0.15):
    """Contiguous runs whose 20 ms frame RMS sits below threshold_dbfs."""
    if not samples or not sr:
        return []
    frame = max(1, int(sr * frame_ms / 1000.0))
    threshold = 10.0 ** (threshold_dbfs / 20.0)
    quiet = []
    for start in range(0, len(samples), frame):
        chunk = samples[start : start + frame]
        rms = math.sqrt(sum(v * v for v in chunk) / len(chunk))
        quiet.append(rms < threshold)
    segments = []
    run_start = None
    for i, is_quiet in enumerate(quiet + [False]):
        if is_quiet and run_start is None:
            run_start = i
        elif not is_quiet and run_start is not None:
            start_s = run_start * frame / float(sr)
            end_s = min(i * frame, len(samples)) / float(sr)
            if end_s - start_s >= min_duration_s:
                segments.append({
                    "start_s": round(start_s, 3),
                    "end_s": round(end_s, 3),
                    "duration_s": round(end_s - start_s, 3),
                })
            run_start = None
    return segments


def energy_onsets(samples, sr, frame_ms=10, min_gap_s=0.12):
    """Fallback onset guess: sharp frame-energy rises. A cue hint, not truth."""
    if not samples or not sr:
        return []
    frame = max(1, int(sr * frame_ms / 1000.0))
    energies = []
    for start in range(0, len(samples), frame):
        chunk = samples[start : start + frame]
        energies.append(math.sqrt(sum(v * v for v in chunk) / len(chunk)))
    if len(energies) < 3:
        return []
    diffs = [max(0.0, energies[i] - energies[i - 1]) for i in range(1, len(energies))]
    mean = sum(diffs) / len(diffs)
    var = sum((d - mean) ** 2 for d in diffs) / len(diffs)
    cutoff = mean + 2.0 * math.sqrt(var)
    onsets, last = [], -min_gap_s
    if energies and energies[0] > 0.02:
        onsets.append(0.0)
        last = 0.0
    for i, d in enumerate(diffs, start=1):
        t = i * frame / float(sr)
        if d > cutoff and d > 0.02 and t - last >= min_gap_s:
            onsets.append(round(t, 3))
            last = t
    return onsets


# ---------------------------------------------------------------- librosa
def librosa_features(samples, sr):
    """Optional estimators. Each is isolated: one failure never kills a run."""
    librosa = _try_librosa()
    if librosa is None:
        return {"available": False,
                "note": "librosa not installed; run: pip install librosa"}
    import numpy as np

    y = np.asarray(samples, dtype=np.float32)
    out = {"available": True, "estimates_not_facts": True}

    def attempt(key, fn):
        try:
            out[key] = fn()
        except Exception as exc:  # estimator failed; report, do not crash
            out[key] = None
            out[key + "_error"] = "%s: %s" % (type(exc).__name__, exc)

    def tempo_beats():
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")
        tempo_val = float(np.atleast_1d(tempo)[0]) if np.size(tempo) else None
        return {"tempo_bpm": round(tempo_val, 2) if tempo_val else None,
                "beat_times_s": [round(float(b), 3) for b in np.atleast_1d(beats)]}

    attempt("rhythm", tempo_beats)
    attempt("onset_times_s", lambda: [
        round(float(t), 3)
        for t in librosa.onset.onset_detect(y=y, sr=sr, units="time")])

    def chroma():
        c = librosa.feature.chroma_cqt(y=y, sr=sr)
        names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
        mean = c.mean(axis=1)
        order = sorted(range(12), key=lambda i: -float(mean[i]))
        return {"mean_by_pitch_class": {names[i]: round(float(mean[i]), 4)
                                        for i in range(12)},
                "strongest_pitch_classes": [names[i] for i in order[:3]],
                "note": "pitch-class energy, not a key verdict"}

    attempt("chroma", chroma)
    attempt("spectral_centroid_hz_mean", lambda: round(
        float(librosa.feature.spectral_centroid(y=y, sr=sr).mean()), 1))

    def pitch():
        f0, voiced, _prob = librosa.pyin(
            y, fmin=float(librosa.note_to_hz("C2")),
            fmax=float(librosa.note_to_hz("C7")), sr=sr)
        vals = [float(v) for v, ok in zip(f0, voiced)
                if ok and v == v and v > 0]  # v == v drops NaN
        if not vals:
            return {"median_f0_hz": None, "voiced_frames": 0}
        vals.sort()
        return {"median_f0_hz": round(vals[len(vals) // 2], 2),
                "voiced_frames": len(vals)}

    attempt("pitch_pyin", pitch)
    return out


# ---------------------------------------------------------------- commands
def analyze_file(path, with_features=True):
    audio = load_audio(path)
    samples, sr = audio["samples"], audio["sample_rate"]
    result = {
        "file": os.path.basename(path),
        "engine": audio["engine"],
        "sample_rate_hz": sr,
        "channels": audio["channels"],
        "channels_note": audio["channels_note"],
        "mono_mix_analysed": True,
    }
    result.update(basic_stats(samples, sr))
    result["silence_segments"] = silence_segments(samples, sr)
    result["silence_threshold_dbfs"] = SILENCE_DBFS
    if with_features:
        result["librosa"] = librosa_features(samples, sr)
        if not result["librosa"].get("available"):
            result["fallback_onset_times_s"] = energy_onsets(samples, sr)
    return result


def cue_markers(path, kinds=("beat", "onset")):
    """Cut markers for a video editor, from beats/onsets (or fallback)."""
    audio = load_audio(path)
    samples, sr = audio["samples"], audio["sample_rate"]
    markers = []
    feats = librosa_features(samples, sr)
    if feats.get("available"):
        if "beat" in kinds and feats.get("rhythm"):
            for t in feats["rhythm"].get("beat_times_s", []):
                markers.append({"time_s": t, "kind": "beat", "source": "librosa.beat.beat_track"})
        if "onset" in kinds and feats.get("onset_times_s"):
            for t in feats["onset_times_s"]:
                markers.append({"time_s": t, "kind": "onset", "source": "librosa.onset.onset_detect"})
    elif "onset" in kinds:
        for t in energy_onsets(samples, sr):
            markers.append({"time_s": t, "kind": "onset",
                            "source": "stdlib energy-rise fallback (hint only)"})
    markers.sort(key=lambda m: (m["time_s"], m["kind"]))
    return {
        "file": os.path.basename(path),
        "engine": audio["engine"],
        "duration_s": basic_stats(samples, sr)["duration_s"],
        "markers": markers,
        "note": "Snap cuts to markers, then confirm by ear/eye; markers are estimates.",
    }


def qc_file(path, max_gap_s=0.7, min_peak_dbfs=-20.0, min_rms_dbfs=-40.0,
            max_head_tail_s=1.0):
    """Publish gate. Fail loud, never silently pass a check that did not run."""
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        return {"file": os.path.basename(path), "verdict": "fail",
                "checks": [{"check": "audio_present", "status": "fail",
                            "detail": "file missing or empty"}]}
    audio = load_audio(path)
    samples, sr = audio["samples"], audio["sample_rate"]
    stats = basic_stats(samples, sr)
    segments = silence_segments(samples, sr)
    duration = stats["duration_s"]
    internal = [s for s in segments
                if s["start_s"] > 0.05 and s["end_s"] < duration - 0.05]
    head = segments[0]["duration_s"] if segments and segments[0]["start_s"] <= 0.05 else 0.0
    tail = segments[-1]["duration_s"] if segments and segments[-1]["end_s"] >= duration - 0.05 else 0.0
    longest = max([s["duration_s"] for s in internal], default=0.0)

    checks = []

    def add(name, ok, detail, warn=False):
        checks.append({"check": name,
                       "status": "pass" if ok else ("warn" if warn else "fail"),
                       "detail": detail})

    add("audio_present", duration > 0, "duration %.3fs" % duration)
    add("no_clipping", stats["clipping_samples"] == 0,
        "%d samples at/above %.3f full scale" % (stats["clipping_samples"], CLIP_THRESHOLD))
    add("peak_level", stats["peak_dbfs"] >= min_peak_dbfs,
        "peak %.2f dBFS (floor %.2f)" % (stats["peak_dbfs"], min_peak_dbfs))
    add("rms_level", stats["rms_dbfs"] >= min_rms_dbfs,
        "RMS %.2f dBFS (floor %.2f); RMS is not LUFS loudness"
        % (stats["rms_dbfs"], min_rms_dbfs))
    add("silence_gaps", longest <= max_gap_s,
        "longest internal silence %.3fs (limit %.3fs) at %s"
        % (longest, max_gap_s,
           [s for s in internal if s["duration_s"] > max_gap_s] or "none over limit"))
    add("head_tail_silence", head <= max_head_tail_s and tail <= max_head_tail_s,
        "head %.3fs, tail %.3fs (warn over %.3fs)" % (head, tail, max_head_tail_s),
        warn=True)
    verdict = "fail" if any(c["status"] == "fail" for c in checks) else "pass"
    return {"file": os.path.basename(path), "engine": audio["engine"],
            "sample_rate_hz": sr, "channels": audio["channels"],
            "stats": stats, "verdict": verdict, "checks": checks,
            "loudness_note": "Measure LUFS/true-peak with ffmpeg loudnorm; "
                             "dBFS peak/RMS here do not replace it."}


def compare_files(path_a, path_b):
    a = analyze_file(path_a)
    b = analyze_file(path_b)

    def tempo(r):
        rhythm = (r.get("librosa") or {}).get("rhythm") or {}
        return rhythm.get("tempo_bpm")

    def delta(key):
        if a.get(key) is None or b.get(key) is None:
            return None
        return round(b[key] - a[key], 3)

    return {
        "a": a, "b": b,
        "delta_b_minus_a": {
            "duration_s": delta("duration_s"),
            "peak_dbfs": delta("peak_dbfs"),
            "rms_dbfs": delta("rms_dbfs"),
            "tempo_bpm": (round(tempo(b) - tempo(a), 2)
                          if tempo(a) and tempo(b) else None),
        },
        "note": "Same sample-rate/mono handling applied to both; tempo is an estimate.",
    }


def _emit(payload, out_path=None):
    text = json.dumps(payload, indent=2)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        print("wrote %s" % out_path)
    else:
        print(text)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="audiodirector",
        description="Audio CutDirector: measure audio, plan cuts, gate publishing. "
                    "Uses librosa when installed; stdlib WAV fallback otherwise.")
    parser.add_argument("--version", action="version",
                        version="audiodirector " + __version__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("analyze", help="duration, levels, silence, tempo/beats, "
                                       "onsets, chroma, centroid, pitch")
    p.add_argument("file")
    p.add_argument("--out", help="write JSON here instead of stdout")
    p.add_argument("--no-features", action="store_true",
                   help="skip librosa estimators (levels/silence only)")

    p = sub.add_parser("cues", help="beat/onset cut markers as JSON (+CSV)")
    p.add_argument("file")
    p.add_argument("--kinds", default="beat,onset",
                   help="comma list: beat,onset (default both)")
    p.add_argument("--out", help="write JSON cue sheet here")
    p.add_argument("--csv", help="also write markers CSV here")

    p = sub.add_parser("qc", help="publish gate: clipping, silence gaps, levels")
    p.add_argument("file")
    p.add_argument("--max-gap", type=float, default=0.7,
                   help="longest allowed internal silence, seconds (default 0.7)")
    p.add_argument("--min-peak-dbfs", type=float, default=-20.0)
    p.add_argument("--min-rms-dbfs", type=float, default=-40.0)
    p.add_argument("--out", help="write JSON report here")

    p = sub.add_parser("compare", help="two files side by side with deltas")
    p.add_argument("file_a")
    p.add_argument("file_b")
    p.add_argument("--out", help="write JSON here instead of stdout")

    args = parser.parse_args(argv)
    try:
        if args.command == "analyze":
            _emit(analyze_file(args.file, with_features=not args.no_features), args.out)
        elif args.command == "cues":
            kinds = tuple(k.strip() for k in args.kinds.split(",") if k.strip())
            sheet = cue_markers(args.file, kinds=kinds)
            if args.csv:
                with open(args.csv, "w", newline="", encoding="utf-8") as fh:
                    writer = csv.writer(fh)
                    writer.writerow(["time_s", "kind", "source"])
                    for m in sheet["markers"]:
                        writer.writerow([m["time_s"], m["kind"], m["source"]])
                print("wrote %s" % args.csv)
            _emit(sheet, args.out)
        elif args.command == "qc":
            report = qc_file(args.file, max_gap_s=args.max_gap,
                             min_peak_dbfs=args.min_peak_dbfs,
                             min_rms_dbfs=args.min_rms_dbfs)
            _emit(report, args.out)
            return 0 if report["verdict"] == "pass" else 1
        elif args.command == "compare":
            _emit(compare_files(args.file_a, args.file_b), args.out)
    except (FileNotFoundError, RuntimeError, ValueError, wave.Error) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
