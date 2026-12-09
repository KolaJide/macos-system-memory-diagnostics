import unittest

from prometheus_client import generate_latest

from app.metrics_exporter import (
    update_metrics,
    physical_memory,
    page_size,
    swap_used,
    kernel_pressure,
    sustained_detected,
)


class TestMetricsExporter(unittest.TestCase):

    def setUp(self):
        self.metrics = {
            "physical_memory_bytes": 8589934592,
            "page_size_bytes": 16384,
            "vm_statistics": {
                "Pages free": 4000,
                "Pages active": 60000,
                "Swapins": 1000,
            },
            "swap": {
                "total_bytes": 10737418240,
                "used_bytes": 9663676416,
                "free_bytes": 1073741824,
            },
            "kernel_pressure_level": 2,
        }

    def test_update_native_metrics(self):
        update_metrics(self.metrics)

        self.assertEqual(physical_memory._value.get(), 8589934592)
        self.assertEqual(page_size._value.get(), 16384)
        self.assertEqual(swap_used._value.get(), 9663676416)
        self.assertEqual(kernel_pressure._value.get(), 2)

    def test_update_diagnostic_metrics(self):
        diagnostics = {
            "fixed_threshold": {
                "warnings": ["High swap usage"],
                "indicators": {
                    "compressed_memory_percentage": 25.0,
                    "swap_usage_percentage": 90.0,
                },
            },
            "multi_metric_correlation": {
                "warnings": [],
                "indicators": {
                    "compressed_memory_percentage": 25.0,
                    "swap_usage_percentage": 90.0,
                },
            },
            "sustained_condition": {
                "warnings": ["Sustained condition detected"],
                "indicators": {
                    "sustained_condition_detected": True,
                    "qualifying_samples": 3,
                },
            },
        }

        update_metrics(self.metrics, diagnostics)

        output = generate_latest().decode("utf-8")

        self.assertIn(
            'macos_memory_diagnostic_warning{method="fixed_threshold"} 1.0',
            output,
        )
        self.assertIn(
            'macos_memory_diagnostic_warning{method="multi_metric_correlation"} 0.0',
            output,
        )
        self.assertIn(
            "macos_memory_sustained_qualifying_samples 3.0",
            output,
        )

    def test_invalid_metrics_input(self):
        with self.assertRaises(ValueError):
            update_metrics(None)


if __name__ == "__main__":
    unittest.main()
