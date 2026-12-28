import tempfile
import unittest
import wave
from pathlib import Path

from run_asr import validate_audio
from score import edits, evaluate, normalize, read_rows


class VietSpeechTests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize("  HA\u0300—NỘI, 2026!"), "hà nội 2026")
        self.assertNotEqual(normalize("mưa"), normalize("mua"))

    def test_distance(self):
        self.assertEqual(edits("xin", ""), 3)
        self.assertEqual(edits("a", "abc"), 2)
        self.assertEqual(edits(["mưa"], ["mua"]), 1)

    def test_demo(self):
        rows = read_rows(Path(__file__).resolve().parents[1] / "examples" / "demo.csv")
        report = evaluate(rows)
        self.assertEqual(report["overall"]["token_errors"], 2)
        self.assertEqual(report["central"]["char_errors"], 1)
        self.assertEqual(report["north"]["cer_pct"], 0)
        self.assertEqual(report["south"]["wer_pct"], 25)
        self.assertNotIn("unknown", report)

    def test_corpus_weighting_and_silent_prediction(self):
        rows = [dict(region="north", reference="xin chào bạn", hypothesis="xin chào bạn"),
                dict(region="unknown", reference="chào", hypothesis="")]
        result = evaluate(rows)
        self.assertEqual(result["overall"]["wer_pct"], 25)
        self.assertEqual(result["unknown"]["cer_pct"], 100)

    def test_reject_invalid_csv(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "test.csv"
            for data in ["", "x,north,!,a", "x,no,a,b", "x,north,a,b\nx,south,a,b",
                         "x,north,a", "x,north,a,b,c"]:
                path.write_text("id,region,reference,hypothesis\n" + data, encoding="utf-8-sig")
                with self.assertRaises(ValueError):
                    read_rows(path)

    def test_check_local_audio(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "test.csv"
            with wave.open(str(path.with_suffix(".wav")), "wb") as f:
                f.setparams((1, 2, 16000, 0, "NONE", "NONE"))
                f.writeframes(bytes(3200))
            rows = [dict(id="one", audio="test.wav")]
            self.assertAlmostEqual(validate_audio(path, rows), 0.1)
            with self.assertRaises(ValueError):
                validate_audio(path, [dict(id="one", audio=".")])


if __name__ == "__main__":
    unittest.main()
