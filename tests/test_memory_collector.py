
import unittest
from unittest.mock import patch

from app.memory_collector import (
    get_physical_memory,
    get_vm_data,
    get_swap_usage,
    get_kernel_pressure_level,
    collect_memory_metrics,
)


class TestMemoryCollector(unittest.TestCase):

    @patch("app.memory_collector.run_command")
    def test_get_physical_memory(self, mock_command):
        mock_command.return_value = "8589934592"

        result = get_physical_memory()

        self.assertEqual(result, 8589934592)

    @patch("app.memory_collector.run_command")
    def test_get_physical_memory_unavailable(self, mock_command):
        mock_command.return_value = None

        result = get_physical_memory()

        self.assertIsNone(result)

    @patch("app.memory_collector.run_command")
    def test_get_vm_data(self, mock_command):
        mock_command.return_value = (
            "Mach Virtual Memory Statistics: "
            "(page size of 16384 bytes)\n"
            "Pages free: 4028.\n"
            "Pages active: 68067.\n"
            '"Translation faults": 12008353109.'
        )

        page_size, statistics = get_vm_data()

        self.assertEqual(page_size, 16384)
        self.assertEqual(statistics["Pages free"], 4028)
        self.assertEqual(statistics["Pages active"], 68067)
        self.assertEqual(
            statistics["Translation faults"],
            12008353109
        )

        # Verify vm_stat was executed only once.
        mock_command.assert_called_once_with(["vm_stat"])

    @patch("app.memory_collector.run_command")
    def test_get_vm_data_unavailable(self, mock_command):
        mock_command.return_value = None

        page_size, statistics = get_vm_data()

        self.assertIsNone(page_size)
        self.assertEqual(statistics, {})

        mock_command.assert_called_once_with(["vm_stat"])

    @patch("app.memory_collector.run_command")
    def test_get_vm_data_without_page_size(self, mock_command):
        mock_command.return_value = "Pages free: 4028."

        page_size, statistics = get_vm_data()

        self.assertIsNone(page_size)
        self.assertEqual(statistics["Pages free"], 4028)

    @patch("app.memory_collector.run_command")
    def test_get_swap_usage(self, mock_command):
        mock_command.return_value = (
            "vm.swapusage: total = 10240.00M "
            "used = 5000.00M free = 5240.00M (encrypted)"
        )

        result = get_swap_usage()

        self.assertEqual(result["total_bytes"], 10737418240)
        self.assertEqual(result["used_bytes"], 5242880000)
        self.assertEqual(result["free_bytes"], 5494538240)

    @patch("app.memory_collector.run_command")
    def test_get_swap_usage_invalid_output(self, mock_command):
        mock_command.return_value = "Invalid swap output"

        result = get_swap_usage()

        self.assertIsNone(result)

    @patch("app.memory_collector.run_command")
    def test_get_kernel_pressure_level(self, mock_command):
        mock_command.return_value = "2"

        result = get_kernel_pressure_level()

        self.assertEqual(result, 2)

    @patch("app.memory_collector.run_command")
    def test_get_kernel_pressure_level_unavailable(self, mock_command):
        mock_command.return_value = None

        result = get_kernel_pressure_level()

        self.assertIsNone(result)


    @patch("app.memory_collector.get_kernel_pressure_level")
    @patch("app.memory_collector.get_swap_usage")
    @patch("app.memory_collector.get_physical_memory")
    @patch("app.memory_collector.get_vm_data")
    def test_collect_memory_metrics(
        self,
        mock_vm_data,
        mock_physical_memory,
        mock_swap,
        mock_pressure
    ):
        mock_vm_data.return_value = (
            16384,
            {"Pages free": 4000, "Pages active": 60000}
        )
        mock_physical_memory.return_value = 8589934592
        mock_swap.return_value = {
            "total_bytes": 10737418240,
            "used_bytes": 5242880000,
            "free_bytes": 5494538240
        }
        mock_pressure.return_value = 2

        result = collect_memory_metrics()

        self.assertIn("timestamp", result)
        self.assertIn("platform", result)
        self.assertEqual(result["architecture"], "arm64")
        self.assertEqual(result["physical_memory_bytes"], 8589934592)
        self.assertEqual(result["page_size_bytes"], 16384)
        self.assertEqual(result["vm_statistics"]["Pages free"], 4000)
        self.assertEqual(result["swap"]["used_bytes"], 5242880000)
        self.assertEqual(result["kernel_pressure_level"], 2)

        mock_vm_data.assert_called_once()


if __name__ == "__main__":
    unittest.main()

