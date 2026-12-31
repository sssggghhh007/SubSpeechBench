"""Local, synthetic tests: python -m unittest discover -s hard -p test_scoring.py."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import score_hard


def jsonl(path, *rows):
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


class HardScoringTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.here = self.root / "hard"
        self.built = self.root / "built"
        self.refs = self.built / "reference"
        self.hard = self.root / "pred-hard"
        self.clean = self.root / "pred-clean"
        for directory in (self.here, self.refs, self.hard, self.clean):
            directory.mkdir(parents=True)
        self.enterContext(patch.multiple(score_hard, ROOT=self.root, HERE=self.here))
        # Synthetic IDs and references in this unit test do not have the release hash.
        self.enterContext(patch.object(score_hard, "check_refs"))

        self.selected = ["a", "b"]
        self.original = self.selected + [f"other{i:02d}" for i in range(27)]
        self.track = {"track": "hard-v1", "ids": self.selected}
        (self.here / "selection.json").write_text(
            json.dumps(self.track), encoding="utf-8"
        )
        (self.built / "COMPLETE.json").write_text(
            json.dumps(self.track), encoding="utf-8"
        )
        jsonl(
            self.built / "inputs.jsonl",
            *[dict(video_id=k, file=f"{k}.mp4") for k in self.selected],
        )
        jsonl(
            self.root / "manifest.jsonl",
            *[
                dict(
                    video_id=k,
                    lang="en" if k == "a" else "de",
                    chars=5,
                    cues=1,
                    multi=0,
                    timed=1,
                )
                for k in self.original
            ],
        )
        jsonl(
            self.refs / "all.jsonl",
            *[
                dict(
                    video_id=k,
                    start_ms=0,
                    end_ms=1000,
                    lines=["Hello"],
                    timing_score=True,
                )
                for k in self.selected
            ],
        )
        jsonl(
            self.refs / "ignore.jsonl", dict(video_id="a", start_ms=2000, end_ms=3000)
        )
        cue = dict(start=0, end=1, text="Hello")
        jsonl(self.hard / "a.jsonl")  # Explicit empty output, not a missing file.
        jsonl(self.hard / "b.jsonl", cue)
        jsonl(self.clean / "a.jsonl", cue, dict(start=2.1, end=2.8, text="Ignored"))
        jsonl(self.clean / "b.jsonl", cue)
        for k in self.original[2:]:
            # Unselected predictions must not even be opened.
            (self.clean / f"{k}.jsonl").write_text("not JSON", encoding="utf-8")

    def test_scores_only_selected_pairs_and_reuses_metric_semantics(self):
        result = score_hard.run(self.built, self.hard, self.clean)
        self.assertEqual(result["track"], "hard-v1")
        self.assertEqual(result["ids"], self.selected)
        self.assertEqual(result["all"]["counts"]["cues"], 2)
        self.assertEqual(result["all"]["exact"], 0.5)
        self.assertEqual(result["by_language"]["de"]["joint100"], 1)
        clean = result["comparison"]["clean"]
        self.assertEqual(list(clean["videos"]), self.selected)
        self.assertEqual(clean["all"]["exact"], 1)
        self.assertEqual(clean["videos"]["a"]["counts"]["ignored"], 1)
        delta = result["comparison"]["hard_minus_clean"]
        self.assertEqual(delta["all"]["exact"], -0.5)
        self.assertEqual(delta["all"]["aligned_cer"], 0.5)
        self.assertEqual(delta["by_language"]["en"]["joint100"], -1)
        self.assertEqual(delta["by_language"]["de"]["joint100"], 0)
        self.assertIsNone(delta["videos"]["a"]["cp"])

    def test_requires_selected_hard_files_and_rejects_unselected_ones(self):
        (self.hard / "a.jsonl").unlink()
        jsonl(self.hard / "other00.jsonl")
        with self.assertRaisesRegex(
            ValueError, r"Hard predictions:.*\['a'\].*\['other00'\]"
        ):
            score_hard.run(self.built, self.hard)

    def test_requires_complete_clean_pairs(self):
        (self.clean / "b.jsonl").unlink()
        with self.assertRaisesRegex(
            ValueError, r"Clean predictions: missing IDs: \['b'\]"
        ):
            score_hard.run(self.built, self.hard, self.clean)

    def test_rejects_unknown_clean_ids(self):
        jsonl(self.clean / "wrong-track.jsonl")
        with self.assertRaisesRegex(
            ValueError, "Clean predictions:.*unexpected IDs:.*wrong-track"
        ):
            score_hard.run(self.built, self.hard, self.clean)

    def test_rejects_same_clean_and_hard_directory(self):
        with self.assertRaisesRegex(ValueError, "separate directories"):
            score_hard.run(self.built, self.hard, self.hard)

    def test_rejects_invalid_build(self):
        jsonl(
            self.built / "inputs.jsonl",
            dict(video_id="a", file="a.mp4"),
            dict(video_id="a", file="b.mp4"),
        )
        with self.assertRaisesRegex(ValueError, "duplicate video IDs"):
            score_hard.run(self.built, self.hard)

    def test_rejects_foreign_ignore_intervals(self):
        jsonl(
            self.refs / "ignore.jsonl",
            dict(video_id="other00", start_ms=2000, end_ms=3000),
        )
        with self.assertRaisesRegex(
            ValueError, "ignore.jsonl:.*unexpected IDs:.*other00"
        ):
            score_hard.run(self.built, self.hard)


if __name__ == "__main__":
    unittest.main()
