import json
import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(name: str, filename: str):
    spec = spec_from_file_location(name, ROOT / "pipeline" / filename)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestREITValuePipeline(unittest.TestCase):
    def test_universe_scores_all_36_global_reits(self):
        s1 = _load("s1", "01_score_universe.py")
        res = s1.run_scoring()
        self.assertEqual(res["universe_count"], 36)
        self.assertGreaterEqual(len(res["country_summary"]), 9)

    def test_consensus_charter_guardrails_and_outputs(self):
        s2 = _load("s2", "02_build_charter_and_reports.py")
        out = s2.run_build()
        charter = json.loads(Path(out["charter"]).read_text(encoding="utf-8"))
        pm = charter["portfolio_metrics"]
        self.assertAlmostEqual(pm["weight_sum_pct"], 100.0, places=2)
        self.assertEqual(pm["us_situs_pct"], 0.0)
        self.assertLessEqual(pm["uk_cluster_pct"], 33.0)
        gmg = next(p for p in charter["positions"] if p["ticker"] == "GMG.AX")
        self.assertLessEqual(gmg["target_pct"], 8.0)
        self.assertTrue(Path(out["screener"]).exists())
        self.assertTrue(Path(out["debate"]).exists())
        self.assertTrue(Path(out["dashboard"]).exists())


if __name__ == "__main__":
    unittest.main()
