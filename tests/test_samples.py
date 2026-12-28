"""The skill's Python scanner must agree with the same samples the browser scanner is tested on."""
import base64, json, sys, time, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugin/skills/promptfortify/scripts"))
from scan_prompt import scan, MAX_BYTES
SAMPLES = json.loads((ROOT / "tests/fixtures/prompt-samples.json").read_text(encoding="utf-8"))

def high(text):
    return sorted({f["category"] for f in scan(text.encode())["findings"] if f["severity"] == "high"})

class Samples(unittest.TestCase):
    def test_normal_prompts(self):
        for s in SAMPLES["normal"]:
            with self.subTest(s): self.assertEqual(high(s), [])
    def test_sensitive_and_attacks(self):
        for s in SAMPLES["sensitive"] + SAMPLES["attacks"]:
            with self.subTest(s): self.assertNotEqual(high(s), [])
    def test_large_encoded_block(self):
        self.assertIn("decoded-override", high(base64.b64encode(SAMPLES["attacks"][0].encode() * 3000).decode()))
    def test_repetitive_input_stays_fast(self):
        for unit in ("\n", "\n ", "ignore all ", "run without "):
            with self.subTest(unit):
                start = time.perf_counter(); scan((unit * (400_000 // len(unit))).encode())
                self.assertLess(time.perf_counter() - start, 10)

if __name__ == "__main__":
    unittest.main()
