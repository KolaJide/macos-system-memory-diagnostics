
import unittest
from unittest.mock import patch

from app.memory_collector import (
    get_physical_memory,
    get_vm_page_size,
    get_vm_statistics,
    get_swap_usage,
    get_kernel_pressure_level,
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
    def test_get_vm_page_size(self, mock_command):
        mock_command.return_value = (
            "Mach Virtual Memory Statistics: "
            "(page size of 16384 bytes)"
        )

        result = get_vm_page_size()

        self.assertEqual(result, 16384)

    @patch("app.memory_collector.run_command")
    def test_get_vm_page_size_unavailable(self, mock_command):
        mock_command.return_value = None

        result = get_vm_page_size()

        self.assertIsNone(result)

    @patch("app.memory_collector.run_command")
    def test_get_vm_statistics(self, mock_command):
        mock_command.return_value = (
            "Pages free: 4028.\n"
            "Pages active: 68067.\n"
            '"Translation faults": 12008353109.'
        )

        result = get_vm_statistics()

        self.assertEqual(result["Pages free"], 4028)
        self.assertEqual(result["Pages active"], 68067)
        self.assertEqual(result["Translation faults"], 12008353109)

    @patch("app.memory_collector.run_command")
    def test_get_vm_statistics_unavailable(self, mock_command):
        mock_command.return_value = None

        result = get_vm_statistics()

        self.assertEqual(result, {})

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


if __name__ == "__main__":
    unittest.main()
