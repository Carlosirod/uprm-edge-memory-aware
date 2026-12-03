import unittest

from src.memory_manager import MemoryManager
from src.errors import MemoryLimitError


class TestMemoryManager(unittest.TestCase):

    def setUp(self):
        self.memory = MemoryManager()

    def test_integer_array_size(self):
        self.assertEqual(
            self.memory.calculate_array_size("int", 10),
            40
        )

    def test_float_array_size(self):
        self.assertEqual(
            self.memory.calculate_array_size("float", 20),
            80
        )

    def test_multiple_allocations(self):
        self.memory.enter_function("test")

        self.memory.allocate_array("int", 10)
        self.memory.allocate_array("float", 20)

        self.assertEqual(self.memory.current_usage(), 120)

    def test_zero_size_array(self):
        self.memory.enter_function("test")

        self.memory.allocate_array("int", 0)

        self.assertEqual(self.memory.current_usage(), 0)

    def test_memory_release(self):
        self.memory.enter_function("test")
        self.memory.allocate_array("int", 10)

        self.memory.exit_function()

        self.assertEqual(self.memory.current_usage(), 0)
        self.assertEqual(len(self.memory.call_stack), 0)

    def test_independent_function_calls(self):
        self.memory.enter_function("test")
        self.memory.allocate_array("int", 10)
        self.memory.exit_function()

        self.memory.enter_function("test")

        self.assertEqual(self.memory.current_usage(), 0)

        self.memory.exit_function()

    def test_nested_function_calls(self):
        self.memory.enter_function("outer")
        self.memory.allocate_array("int", 10)

        self.memory.enter_function("inner")
        self.memory.allocate_array("float", 20)

        self.assertEqual(self.memory.current_usage(), 80)

        self.memory.exit_function()

        self.assertEqual(self.memory.current_usage(), 40)

        self.memory.exit_function()

        self.assertEqual(self.memory.current_usage(), 0)

    def test_recursive_function_calls(self):
        self.memory.enter_function("recursive")
        self.memory.allocate_array("int", 5)

        self.memory.enter_function("recursive")
        self.memory.allocate_array("int", 10)

        self.assertEqual(self.memory.current_usage(), 40)

        self.memory.exit_function()

        self.assertEqual(self.memory.current_usage(), 20)

    def test_untracked_array_types(self):
        self.memory.enter_function("test")

        self.memory.allocate_array("bool", 100)
        self.memory.allocate_array("string", 100)

        self.assertEqual(self.memory.current_usage(), 0)

    def test_invalid_array_size(self):
        self.memory.enter_function("test")

        for size in (-5, 2.5, True):
            with self.subTest(size=size):
                with self.assertRaises(MemoryLimitError):
                    self.memory.allocate_array("int", size)

        self.assertEqual(self.memory.current_usage(), 0)

    def test_allocation_without_function(self):
        self.memory.allocate_array("int", 10)

        self.assertEqual(self.memory.current_usage(), 0)

    def test_existing_budget_enforcement(self):
        self.memory.enter_function("test", 40)

        self.memory.allocate_array("int", 10)

        with self.assertRaises(MemoryLimitError):
            self.memory.allocate_array("int", 1)

        self.assertEqual(self.memory.current_usage(), 40)


if __name__ == "__main__":
    unittest.main()