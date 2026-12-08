
import unittest

from app.diagnostics import (
    diagnose_fixed_threshold,
    diagnose_multi_metric
)


class TestFixedThresholdDiagnostics(unittest.TestCase):

    def test_normal_memory_conditions(self):
        metrics = {
            "physical_memory_bytes": 8589934592,
            "page_size_bytes": 16384,
            "vm_statistics": {
                "Pages stored in compressor": 50000
            },
            "swap": {
                "total_bytes": 10737418240,
                "used_bytes": 5242880000,
                "free_bytes": 5494538240
            },
            "kernel_pressure_level": 0
        }

        result = diagnose_fixed_threshold(metrics)

        self.assertEqual(result["warnings"], [])
        self.assertEqual(result["method"], "fixed_threshold")

    def test_high_compressed_memory(self):
        metrics = {
            "physical_memory_bytes": 8589934592,
            "page_size_bytes": 16384,
            "vm_statistics": {
                "Pages stored in compressor": 120000
            },
            "swap": None,
            "kernel_pressure_level": None
        }

        result = diagnose_fixed_threshold(metrics)

        self.assertIn(
            "High compressed memory percentage",
            result["warnings"]
        )

    def test_high_swap_utilisation(self):
        metrics = {
            "physical_memory_bytes": 8589934592,
            "page_size_bytes": 16384,
            "vm_statistics": {},
            "swap": {
                "total_bytes": 10737418240,
                "used_bytes": 10000000000,
                "free_bytes": 737418240
            },
            "kernel_pressure_level": None
        }

        result = diagnose_fixed_threshold(metrics)

        self.assertIn(
            "High swap utilisation",
            result["warnings"]
        )

    def test_both_thresholds_exceeded(self):
        metrics = {
            "physical_memory_bytes": 8589934592,
            "page_size_bytes": 16384,
            "vm_statistics": {
                "Pages stored in compressor": 120000
            },
            "swap": {
                "total_bytes": 10737418240,
                "used_bytes": 10000000000,
                "free_bytes": 737418240
            },
            "kernel_pressure_level": 2
        }

        result = diagnose_fixed_threshold(metrics)

        self.assertEqual(len(result["warnings"]), 2)

    def test_missing_measurements(self):
        metrics = {
            "physical_memory_bytes": None,
            "page_size_bytes": None,
            "vm_statistics": {},
            "swap": None,
            "kernel_pressure_level": None
        }

        result = diagnose_fixed_threshold(metrics)

        self.assertEqual(result["warnings"], [])
        self.assertIsNone(
            result["indicators"]["kernel_pressure_level"]
        )

class TestMultiMetricDiagnostics(unittest.TestCase):

    def test_normal_conditions(self):
        metrics = {
            "physical_memory_bytes": 8589934592,
            "page_size_bytes": 16384,
            "vm_statistics": {
                "Pages stored in compressor": 50000
            },
            "swap": {
                "total_bytes": 10737418240,
                "used_bytes": 5242880000,
                "free_bytes": 5494538240
            }
        }

        result = diagnose_multi_metric(metrics)

        self.assertEqual(result["warnings"], [])
        self.assertEqual(
            result["method"],
            "multi_metric_correlation"
        )

    def test_only_compressed_memory_high(self):
        metrics = {
            "physical_memory_bytes": 8589934592,
            "page_size_bytes": 16384,
            "vm_statistics": {
                "Pages stored in compressor": 120000
            },
            "swap": {
                "total_bytes": 10737418240,
                "used_bytes": 5242880000
            }
        }

        result = diagnose_multi_metric(metrics)

        self.assertEqual(result["warnings"], [])
        self.assertEqual(
            result["indicators"]["signals_detected"],
            ["high_compressed_memory"]
        )

    def test_only_swap_utilisation_high(self):
        metrics = {
            "physical_memory_bytes": 8589934592,
            "page_size_bytes": 16384,
            "vm_statistics": {},
            "swap": {
                "total_bytes": 10737418240,
                "used_bytes": 10000000000
            }
        }

        result = diagnose_multi_metric(metrics)

        self.assertEqual(result["warnings"], [])
        self.assertEqual(
            result["indicators"]["signals_detected"],
            ["high_swap_utilisation"]
        )

    def test_both_signals_high(self):
        metrics = {
            "physical_memory_bytes": 8589934592,
            "page_size_bytes": 16384,
            "vm_statistics": {
                "Pages stored in compressor": 120000
            },
            "swap": {
                "total_bytes": 10737418240,
                "used_bytes": 10000000000
            }
        }

        result = diagnose_multi_metric(metrics)

        self.assertEqual(
            result["warnings"],
            ["Multiple memory pressure indicators detected"]
        )

        self.assertEqual(
            len(result["indicators"]["signals_detected"]),
            2
        )

    def test_missing_measurements(self):
        metrics = {
            "physical_memory_bytes": None,
            "page_size_bytes": None,
            "vm_statistics": {},
            "swap": None
        }

        result = diagnose_multi_metric(metrics)

        self.assertEqual(result["warnings"], [])
        self.assertEqual(
            result["indicators"]["signals_detected"],
            []
        )

if __name__ == "__main__":
    unittest.main()
