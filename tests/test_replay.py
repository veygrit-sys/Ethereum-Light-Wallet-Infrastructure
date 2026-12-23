"""Local checks of the archived receipt and length model, with no upstream execution."""
import itertools
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from integration import replay, replay_sizes as sizes

RESULT = json.loads(replay.BASE.with_suffix(".json").read_text())


class TestReplay(unittest.TestCase):
    def test_pins(self):
        pins = {r["id"]: r["blob"] for r in replay.LOCK}
        self.assertEqual(pins, RESULT["source_blobs"])
        self.assertEqual(set(pins), set(replay.NAMES))
        for item in replay.LOCK:
            with self.assertRaisesRegex(ValueError, "source blob mismatch"):
                replay.verify_blob(item, b"changed")

    def test_wallet_receipt(self):
        w = RESULT["LW-007"]
        self.assertEqual(w["distinct_fields"], 142)
        self.assertEqual(len(w["packets"]), 8)
        for row in w["packets"]:
            self.assertEqual(row["matched"], 71)
            expected = (0, 71, 0, 0) if row["block"] else (71, 0, 12, 1)
            self.assertEqual(tuple(row[k] for k in ("allowed","held","zero","absent")), expected)
        self.assertEqual(w["retry"], {"recovered":71,"held":71,"total_bytes":86060 + 191843})
        self.assertEqual(set(w["controls"]), {
            "other_block","truncated","other_query","pause","revision_drift"})

    def test_two_sizes_against_enumeration(self):
        # Compare against every pair of distinct observed ceilings covering the maximum.
        for values in itertools.combinations_with_replacement(range(1, 6), 5):
            options = sorted(set(values))
            if len(options) < 2:
                continue
            best = min((sum(a if x <= a else b for x in values), a, b)
                       for a,b in itertools.combinations(options, 2) if b >= max(values))
            (a,b), total = sizes._two_bins(values)
            self.assertEqual((total,a,b), best)

    def test_overflow_is_never_truncated(self):
        row = sizes._apply([1,2,3,4,9], (2,4), 12)
        self.assertEqual(row["overflow"], 1)
        self.assertEqual(row["rounded_mean"], (2+2+4+4+9)/5)
        self.assertEqual(row["length_count"], 3)

    def test_transfer_receipt(self):
        sizes_run = RESULT["LW-009"]
        self.assertEqual(sizes_run["circular_decodes"], 4 * 64 * 2)
        self.assertEqual(sizes_run["held_out_decodes"], 64 * 2)
        self.assertEqual(sizes_run["two_bins_B"], [86339, 98819])
        fit = sizes_run["fit"]
        a,b = sizes_run["transfer"]
        self.assertEqual([r["overflow"] for r in (fit,a,b)], [0,1,64])
        for row in (fit,a,b):
            self.assertEqual(row["cases"], row["n_small"] + row["n_large"] + row["overflow"])
            self.assertEqual(row["half"], row["rounded_mean"] + 191843 / 2)
        self.assertLess(fit["half"], 191843)
        self.assertLess(a["raw_mean"] + 191843 / 2, 191843)
        self.assertGreater(a["half"], 191843)


if __name__ == "__main__":
    unittest.main()
