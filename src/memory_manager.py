from src.errors import MemoryLimitError


class MemoryManager:
    """
    Tracks memory allocations independently for each function call.
    Only integer and floating-point arrays count toward memory usage.
    """

    TYPE_SIZE = {
        "int": 4,
        "float": 4
    }

    def __init__(self):
        self.call_stack = []

    def enter_function(self, function_name, budget_bytes=None):
        """Create an independent memory scope for a function call."""

        self.call_stack.append({
            "function": function_name,
            "budget": budget_bytes,
            "used": 0
        })

    def exit_function(self):
        """Release the tracked memory of the current function call."""

        if not self.call_stack:
            raise RuntimeError("No active memory scope")

        self.call_stack.pop()

    def calculate_array_size(self, element_type, size):
        """Calculate the tracked size of an array in bytes."""

        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            raise MemoryLimitError(
                "Array size must be a non-negative integer"
            )

        if element_type in ("bool", "string"):
            return 0

        if element_type not in self.TYPE_SIZE:
            raise MemoryLimitError(
                f"Unsupported array type '{element_type}'"
            )

        return size * self.TYPE_SIZE[element_type]

    def allocate_array(self, element_type, size):
        """Register an array allocation and enforce the function's budget."""

        allocation = self.calculate_array_size(element_type, size)

        if not self.call_stack:
            return

        current_call = self.call_stack[-1]

        used = current_call["used"]
        budget = current_call["budget"]

        new_usage = used + allocation

        if budget is not None and new_usage > budget:
            raise MemoryLimitError(
                f"@memory budget exceeded in "
                f"'{current_call['function']}': "
                f"limit={budget} bytes, "
                f"used={used} bytes, "
                f"requested={allocation} bytes, "
                f"required={new_usage} bytes"
            )

        current_call["used"] = new_usage

    def current_usage(self):
        """Return the tracked memory usage of the current function."""

        if not self.call_stack:
            return 0

        return self.call_stack[-1]["used"]