from src.errors import InterpreterError


class Environment:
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