class InterpreterError(Exception):
    pass

class MemoryLimitError(InterpreterError):
    """Raised when a memory budget is exceeded."""
    pass


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value