from src.errors import InterpreterError


class Environment:
    """
    Runtime environment for UEDGE variables.

    Each environment stores variables in its own scope and may
    reference a parent environment.

    Methods:
        define(name, value): Declare a variable in the current scope.
        get(name): Retrieve a variable from the current or parent scope.
        assign(name, value): Update an existing variable.
        create_child(): Create a nested environment.

    Raises:
        InterpreterError: If a variable is undefined or already
        declared in the current scope.
    """
    def __init__(self, parent=None):
        self.variables = {}
        self.parent = parent

    def define(self, name, value):
        if name in self.variables:
            raise InterpreterError(
                f"Variable '{name}' is already defined"
            )

        self.variables[name] = value

    def get(self, name):
        if name in self.variables:
            return self.variables[name]

        if self.parent is not None:
            return self.parent.get(name)

        raise InterpreterError(
            f"Variable '{name}' is not defined"
        )

    def assign(self, name, value):
        if name in self.variables:
            self.variables[name] = value
            return

        if self.parent is not None:
            self.parent.assign(name, value)
            return

        raise InterpreterError(
            f"Variable '{name}' is not defined"
        )

    def create_child(self):
        return Environment(parent=self)