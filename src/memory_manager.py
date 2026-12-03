
class MemoryLimitError(Exception):
    pass


class MemoryManager:
    TYPE_SIZE = {
        "int": 4,
        "float": 4
    }

    def __init__(self):
        self.call_stack = []

    def enter_function(self, function_name, budget_bytes):
        self.call_stack.append({
            "function": function_name,
            "budget": budget_bytes,
            "used": 0
        })

    def exit_function(self):
        if not self.call_stack:
            raise RuntimeError("No active memory scope")

        self.call_stack.pop()

    def allocate_array(self, element_type, size):
        if element_type not in self.TYPE_SIZE:
            raise MemoryLimitError(
                f"Unsupported array type '{element_type}'"
            )

        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            raise MemoryLimitError(
                "Array size must be a non-negative integer"
            )

        if not self.call_stack:
            return

        allocation = size * self.TYPE_SIZE[element_type]
        current_call = self.call_stack[-1]

        new_usage = current_call["used"] + allocation

        if new_usage > current_call["budget"]:
            raise MemoryLimitError(
                f"@memory budget exceeded in "
                f"'{current_call['function']}'"
            )

        current_call["used"] = new_usage

    def current_usage(self):
        if not self.call_stack:
            return 0

        return self.call_stack[-1]["used"]
