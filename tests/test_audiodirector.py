"""Stdlib-only tests: synthetic WAVs, fallback analysis, QC, catalog.

Run: python -m unittest discover -s tests -v
No librosa required; when librosa is installed the same files exercise the
librosa engine, and assertions stay engine-agnostic.
"""
import json
import math
import os
import struct
import sys
import tempfile
import unittest
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

import audiodirector as ad  # noqa: E402

SR = 16000


def write_wav(path, segments, sr=SR, channels=1):
    """segments: list of (duration_s, amplitude, freq_hz). Amplitude 0 = silence.
    Amplitude >= 1.0 produces clipped samples."""
    frames = bytearray()
    t = 0
    for duration, amp, freq in segments:
        n = int(duration * sr)
        for i in range(n):
            v = amp * math.sin(2 * math.pi * freq * (t + i) / sr) if amp else 0.0
            v = max(-1.0, min(1.0, v))
            sample = struct.pack("<h", int(v * 32767))
            frames += sample * channels
        t += n
    with wave.open(path, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(frames))
    return path


class TempWavCase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="audiodirector-test-")

    def wav(self, name, segments, **kw):
        return write_wav(os.path.join(self.dir, name), segments, **kw)


class TestFallbackAnalysis(TempWavCase):
    def test_sine_levels_and_duration(self):
        path = self.wav("sine.wav", [(1.0, 0.5, 440)])
        r = ad.analyze_file(path, with_features=False)
        self.assertAlmostEqual(r["duration_s"], 1.0, places=2)
        self.assertEqual(r["sample_rate_hz"], SR)
        self.assertEqual(r["channels"], 1)
        self.assertAlmostEqual(r["peak_dbfs"], -6.02, delta=0.2)
        self.assertAlmostEqual(r["rms_dbfs"], -9.03, delta=0.3)
        self.assertEqual(r["clipping_samples"], 0)
        self.assertEqual(r["silence_segments"], [])

    def test_silence_gap_detected(self):
        path = self.wav("gap.wav", [(0.5, 0.5, 440), (1.2, 0.0, 0), (0.5, 0.5, 440)])
        r = ad.analyze_file(path, with_features=False)
        gaps = [s for s in r["silence_segments"] if s["duration_s"] > 0.7]
        self.assertEqual(len(gaps), 1)
        self.assertAlmostEqual(gaps[0]["start_s"], 0.5, delta=0.05)
        self.assertAlmostEqual(gaps[0]["duration_s"], 1.2, delta=0.05)

    def test_clipping_counted(self):
        path = self.wav("clip.wav", [(0.5, 1.5, 440)])
        r = ad.analyze_file(path, with_features=False)
        self.assertGreater(r["clipping_samples"], 0)
        self.assertGreater(r["peak_dbfs"], -0.1)

    def test_stereo_channels_reported(self):
        path = self.wav("stereo.wav", [(0.5, 0.4, 330)], channels=2)
        r = ad.analyze_file(path, with_features=False)
        self.assertEqual(r["channels"], 2)
        self.assertAlmostEqual(r["duration_s"], 0.5, places=2)

    def test_energy_onsets_find_bursts(self):
        path = self.wav("bursts.wav",
                        [(0.3, 0.0, 0), (0.2, 0.7, 440), (0.5, 0.0, 0),
                         (0.2, 0.7, 440), (0.3, 0.0, 0)])
        audio = ad.load_audio(path)
        onsets = ad.energy_onsets(audio["samples"], audio["sample_rate"])
        self.assertTrue(any(abs(t - 0.3) < 0.1 for t in onsets), onsets)
        self.assertTrue(any(abs(t - 1.0) < 0.1 for t in onsets), onsets)

    def test_missing_file_and_non_wav_without_librosa(self):
        with self.assertRaises(FileNotFoundError):
            ad.analyze_file(os.path.join(self.dir, "nope.wav"))
        if ad._try_librosa() is None:
            fake = os.path.join(self.dir, "song.mp3")
            with open(fake, "wb") as fh:
                fh.write(b"not audio")
            with self.assertRaises(RuntimeError) as ctx:
                ad.analyze_file(fake)
            self.assertIn("pip install librosa", str(ctx.exception))


class TestQcGate(TempWavCase):
    def test_clean_take_passes(self):
        path = self.wav("clean.wav", [(2.0, 0.5, 440)])
        report = ad.qc_file(path)
        self.assertEqual(report["verdict"], "pass", report["checks"])

    def test_long_gap_fails(self):
        path = self.wav("gap.wav", [(0.5, 0.5, 440), (1.2, 0.0, 0), (0.5, 0.5, 440)])
        report = ad.qc_file(path, max_gap_s=0.7)
        self.assertEqual(report["verdict"], "fail")
        failed = [c["check"] for c in report["checks"] if c["status"] == "fail"]
        self.assertIn("silence_gaps", failed)
        # Same file passes a deliberately relaxed long-form limit.
        self.assertEqual(ad.qc_file(path, max_gap_s=1.5)["verdict"], "pass")

    def test_clipping_fails(self):
        path = self.wav("clip.wav", [(0.5, 1.5, 440)])
        report = ad.qc_file(path)
        self.assertEqual(report["verdict"], "fail")
        self.assertIn("no_clipping",
                      [c["check"] for c in report["checks"] if c["status"] == "fail"])

    def test_too_quiet_fails(self):
        path = self.wav("quiet.wav", [(1.0, 0.001, 440)])
        self.assertEqual(ad.qc_file(path)["verdict"], "fail")

    def test_missing_audio_fails_not_crashes(self):
        report = ad.qc_file(os.path.join(self.dir, "missing.wav"))
        self.assertEqual(report["verdict"], "fail")

    def test_qc_never_modifies_input(self):
        path = self.wav("keep.wav", [(0.5, 0.5, 440)])
        with open(path, "rb") as fh:
            before = fh.read()
        ad.qc_file(path)
        ad.analyze_file(path, with_features=False)
        ad.cue_markers(path)
        with open(path, "rb") as fh:
            self.assertEqual(fh.read(), before)


class TestCuesAndCompare(TempWavCase):
    def test_cue_markers_sorted(self):
        path = self.wav("bursts.wav",
                        [(0.3, 0.0, 0), (0.2, 0.7, 440), (0.5, 0.0, 0),
                         (0.2, 0.7, 440), (0.3, 0.0, 0)])
        sheet = ad.cue_markers(path)
        times = [m["time_s"] for m in sheet["markers"]]
        self.assertEqual(times, sorted(times))
        self.assertTrue(times, "expected at least one marker")

    def test_compare_deltas(self):
        a = self.wav("a.wav", [(1.0, 0.25, 440)])
        b = self.wav("b.wav", [(2.0, 0.5, 440)])
        r = ad.compare_files(a, b)
        self.assertAlmostEqual(r["delta_b_minus_a"]["duration_s"], 1.0, places=2)
        self.assertAlmostEqual(r["delta_b_minus_a"]["peak_dbfs"], 6.02, delta=0.3)


class TestCatalogIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "catalog", "recipes.json")) as fh:
            cls.catalog = json.load(fh)

    def test_counts_48_and_8x6(self):
        recipes = self.catalog["recipes"]
        self.assertEqual(len(recipes), 48)
        self.assertEqual(self.catalog["recipe_count"], 48)
        self.assertEqual(len(self.catalog["categories"]), 8)
        for cat in self.catalog["categories"]:
            self.assertEqual(
                len([r for r in recipes if r["category"] == cat]), 6, cat)

    def test_unique_ids_and_schema(self):
        ids = [r["id"] for r in self.catalog["recipes"]]
        self.assertEqual(len(ids), len(set(ids)))
        required = {"id", "name", "category", "question_it_answers",
                    "librosa_api", "inputs", "outputs", "agent_decision",
                    "pitfalls", "cost"}
        for r in self.catalog["recipes"]:
            self.assertTrue(required.issubset(r.keys()), r["id"])
            self.assertIn(r["cost"], ("fast", "medium", "heavy"))
            self.assertTrue(r["librosa_api"], r["id"])
            for api in r["librosa_api"]:
                self.assertTrue(api.startswith("librosa."), api)

    def test_docs_cover_every_recipe(self):
        with open(os.path.join(ROOT, "docs", "index.html")) as fh:
            index = fh.read()
        with open(os.path.join(ROOT, "docs", "recipe-catalog.md")) as fh:
            catalog_md = fh.read()
        for r in self.catalog["recipes"]:
            self.assertIn(r["id"], index)
            self.assertIn(r["id"], catalog_md)


class TestExamplesAndTemplates(unittest.TestCase):
    def test_json_files_valid_and_labelled(self):
        for folder in ("examples", "templates"):
            for name in os.listdir(os.path.join(ROOT, folder)):
                if name.endswith(".json"):
                    with open(os.path.join(ROOT, folder, name)) as fh:
                        data = json.load(fh)
                    self.assertTrue(data.get("example_data"), name)

    def test_five_skills_present(self):
        skills = sorted(os.listdir(os.path.join(ROOT, "skills")))
        self.assertEqual(skills, ["audio-cutdirector", "beat-and-cut-sync",
                                  "music-analysis", "sound-design-cues",
                                  "voice-qc"])
        for skill in skills:
            with open(os.path.join(ROOT, "skills", skill, "SKILL.md")) as fh:
                text = fh.read()
            self.assertIn("name: " + skill, text)
            self.assertIn("description:", text)


if __name__ == "__main__":
    unittest.main()
