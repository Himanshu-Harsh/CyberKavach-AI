from __future__ import annotations

import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.forensics.correlation import correlate  # noqa: E402
from app.forensics.ioc import extract_iocs  # noqa: E402
from app.forensics.planner import build_plan  # noqa: E402


class ForensIQCoreTests(unittest.TestCase):
    def test_apk_plan_uses_static_analysis(self) -> None:
        plan = build_plan("apk", "inspect")
        tools = [step["tool"] for step in plan["steps"]]
        self.assertIn("apk_static", tools)
        self.assertIn("yara", tools)

    def test_ioc_extraction(self) -> None:
        iocs = extract_iocs("Visit http://bad.example.com and 8.8.8.8 hash " + "a" * 64, source_tool="unit")
        values = {ioc.ioc_value for ioc in iocs}
        self.assertIn("http://bad.example.com", values)
        self.assertIn("8.8.8.8", values)
        self.assertIn("a" * 64, values)

    def test_correlation_scoring(self) -> None:
        summary = correlate(
            [
                {"ioc_type": "IP", "ioc_value": "1.2.3.4", "source_tool": "hash_analysis"},
                {"ioc_type": "IP", "ioc_value": "1.2.3.4", "source_tool": "yara"},
            ]
        )
        self.assertEqual(summary["risk_level"], "HIGH")
        self.assertEqual(summary["confidence_score"], Decimal("0.900"))


if __name__ == "__main__":
    unittest.main()
