"""Exercise the real scoring functions with deterministic, offline predictions."""

import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


def load_analyzer():
    source = Path(__file__).resolve().parents[1] / "sentiment_analyzer.py"
    spec = importlib.util.spec_from_file_location("offline_analyzer", source)
    module = importlib.util.module_from_spec(spec)
    dependencies = {name: MagicMock() for name in (
        "nltk", "nltk.sentiment", "nltk.sentiment.vader", "transformers", "numpy"
    )}
    with patch.dict(sys.modules, dependencies):
        spec.loader.exec_module(module)
    return module


class SentimentTests(unittest.TestCase):
    def setUp(self):
        self.analyzer = load_analyzer()

    def test_readme_example(self):
        model = self.analyzer
        model.sia.polarity_scores.return_value = {"compound": 0.4}
        model.bert.return_value = [{"label": "POSITIVE", "score": 0.8}]
        self.assertEqual(model.get_review_score("Good tote"), 82)
        self.assertEqual(model.get_final_sentiment(60, "Good tote"), 66.6)

    def test_negative_prediction_and_input_limit(self):
        self.analyzer.bert.return_value = [{"label": "NEGATIVE", "score": 0.8}]
        self.assertEqual(self.analyzer.bert_score("a" * 512 + "end"), 10)
        self.analyzer.bert.assert_called_once_with("a" * 512)

    def test_transformer_error_uses_neutral_prediction(self):
        self.analyzer.bert.side_effect = RuntimeError("offline")
        with patch("builtins.print"):
            self.assertEqual(self.analyzer.bert_score("Good tote"), 50)

    def test_empty_review_skips_inference_and_bounds_score(self):
        for base, expected in [(-2, 0), (55.126, 55.13), (103, 100)]:
            with self.subTest(base=base):
                self.assertEqual(self.analyzer.get_final_sentiment(base, ""), expected)
        self.analyzer.bert.assert_not_called()
        self.analyzer.sia.polarity_scores.assert_not_called()


if __name__ == "__main__":
    unittest.main()
