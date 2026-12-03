
import ast
import operator

from src.environment import Environment
from src.errors import InterpreterError, ReturnSignal
from src.memory_manager import MemoryManager, MemoryLimitError


class Interpreter:
    def __init__(self):
        self.functions = {}
        self.memory = MemoryManager()
        self.global_environment = Environment()

        self.binary_operations = {
            "+": operator.add,
            "-": operator.sub,
            "*": operator.mul,
            "/": operator.truediv,
            "%": operator.mod,
            "==": operator.eq,
            "!=": operator.ne,
            "<": operator.lt,
            ">": operator.gt,
            "<=": operator.le,
            ">=": operator.ge
        }

    def run(self, statements):
        try:
            for statement in statements:
                self.execute(statement, self.global_environment)
        except ReturnSignal:
            raise InterpreterError(
                "return used outside a function"
            )

    def execute(self, statement, environment):
        if statement is None:
            return

        statement_type = statement["type"]

        if statement_type == "let":
            value = self.evaluate(statement["value"], environment)
            environment.define(statement["name"], value)
            return

        if statement_type == "assignment":
            self.assign(statement["target"], statement["value"], environment)
            return

        if statement_type == "print":
            value = self.evaluate(statement["value"], environment)
            print(self.format_value(value))
            return

        if statement_type == "block":
            block_environment = environment.create_child()

            for child in statement["statements"]:
                self.execute(child, block_environment)

            return

        if statement_type == "function":
            name = statement["name"]

            if name in self.functions:
                raise InterpreterError(
                    f"Function '{name}' is already defined"
                )

            self.functions[name] = {
                "definition": statement,
                "budget_bytes": None
            }
            return

        if statement_type == "memory_function":
            function = statement["function"]
            name = function["name"]

            if name in self.functions:
                raise InterpreterError(
                    f"Function '{name}' is already defined"
                )

            self.functions[name] = {
                "definition": function,
                "budget_bytes": statement["budget_bytes"]
            }
            return

        if statement_type == "if":
            condition = self.evaluate(
                statement["condition"],
                environment
            )

            if condition:
                self.execute(statement["then"], environment)
            elif statement["else"] is not None:
                self.execute(statement["else"], environment)
            return

        if statement_type == "while":
            while self.evaluate(statement["condition"], environment):
                self.execute(statement["body"], environment)
            return

        if statement_type == "for":
            loop_environment = environment.create_child()

            if statement["initial"] is not None:
                self.execute(statement["initial"], loop_environment)

            while (
                statement["condition"] is None
                or self.evaluate(statement["condition"], loop_environment)
            ):
                self.execute(statement["body"], loop_environment)

                if statement["update"] is not None:
                    self.execute(statement["update"], loop_environment)

            return

        if statement_type == "return":
            value = None

            if statement["value"] is not None:
                value = self.evaluate(statement["value"], environment)

            raise ReturnSignal(value)

        if statement_type == "call":
            self.evaluate(statement, environment)
            return

        raise InterpreterError(
            f"Unknown statement type '{statement_type}'"
        )

    def evaluate(self, expression, environment):
        expression_type = expression["type"]

        if expression_type == "literal":
            value = expression["value"]

            if isinstance(value, str):
                try:
                    return ast.literal_eval(value)
                except (ValueError, SyntaxError):
                    raise InterpreterError("Invalid string literal")

            return value

        if expression_type == "variable":
            return environment.get(expression["name"])

        if expression_type == "index":
            target = self.evaluate(
                expression["target"], environment
            )
            index = self.evaluate(
                expression["index"], environment
            )

            if not isinstance(index, int) or isinstance(index, bool):
                raise InterpreterError(
                    "Array index must be an integer"
                )

            try:
                return target[index]
            except (IndexError, TypeError):
                raise InterpreterError("Invalid array index")

        if expression_type == "binary":
            operation = expression["operator"]

            # Logical AND with short-circuit evaluation
            if operation == "and":
                left = self.evaluate(
                    expression["left"], environment
                )

                if not isinstance(left, bool):
                    raise InterpreterError(
                        "Logical AND requires boolean operands"
                    )

                if not left:
                    return False

                right = self.evaluate(
                    expression["right"], environment
                )

                if not isinstance(right, bool):
                    raise InterpreterError(
                        "Logical AND requires boolean operands"
                    )

                return right

            # Logical OR with short-circuit evaluation
            if operation == "or":
                left = self.evaluate(
                    expression["left"], environment
                )

                if not isinstance(left, bool):
                    raise InterpreterError(
                        "Logical OR requires boolean operands"
                    )

                if left:
                    return True

                right = self.evaluate(
                    expression["right"], environment
                )

                if not isinstance(right, bool):
                    raise InterpreterError(
                        "Logical OR requires boolean operands"
                    )

                return right

            # Arithmetic and comparison expressions
            left = self.evaluate(
                expression["left"], environment
            )
            right = self.evaluate(
                expression["right"], environment
            )

            if operation not in self.binary_operations:
                raise InterpreterError(
                    f"Unknown binary operator '{operation}'"
                )

            # Prevent boolean values from being used as numbers
            arithmetic_operators = {"+", "-", "*", "/", "%"}

            if operation in arithmetic_operators:
                if isinstance(left, bool) or isinstance(right, bool):
                    raise InterpreterError(
                        f"Invalid operation: {left} {operation} {right}. "
                        "Arithmetic operators do not accept boolean values"
                    )

            if operation == "/" and right == 0:
                raise InterpreterError("Division by zero")

            if operation == "%" and right == 0:
                raise InterpreterError("Modulo by zero")

            try:
                return self.binary_operations[operation](
                    left, right
                )
            except (TypeError, ValueError, ZeroDivisionError, OverflowError):
                raise InterpreterError(
                    f"Invalid operation: {left} {operation} {right}"
                )

        if expression_type == "unary":
            operation = expression["operator"]
            value = self.evaluate(
                expression["value"], environment
            )

            # Logical NOT
            if operation == "not":
                if not isinstance(value, bool):
                    raise InterpreterError(
                        "Logical NOT requires a boolean operand"
                    )

                return not value

            # Unary minus and plus
            if operation in ("-", "+"):
                if isinstance(value, bool) or not isinstance(
                    value, (int, float)
                ):
                    raise InterpreterError(
                        f"Invalid unary operation: {operation}{value}"
                    )

                if operation == "-":
                    return -value

                return +value

            raise InterpreterError(
                f"Invalid unary operator '{operation}'"
            )

        if expression_type == "call":
            arguments = [
                self.evaluate(argument, environment)
                for argument in expression["arguments"]
            ]

            return self.call_function(
                expression["name"],
                arguments
            )

        if expression_type == "array":
            element_type = expression["element_type"]
            size = self.evaluate(
                expression["size"], environment
            )

            if (
                not isinstance(size, int)
                or isinstance(size, bool)
                or size < 0
            ):
                raise InterpreterError(
                    "Array size must be a non-negative integer"
                )

            if element_type in ("int", "float"):
                try:
                    self.memory.allocate_array(element_type, size)
                except MemoryLimitError as error:
                    raise InterpreterError(str(error))

            return [None] * size

        raise InterpreterError(
            f"Unknown expression type '{expression_type}'"
        )

    def assign(self, target, value_expression, environment):
        value = self.evaluate(
            value_expression, environment
        )

        if target["type"] == "variable":
            environment.assign(target["name"], value)
            return

        if target["type"] == "index":
            array = self.evaluate(
                target["target"], environment
            )
            index = self.evaluate(
                target["index"], environment
            )

            if not isinstance(index, int) or isinstance(index, bool):
                raise InterpreterError(
                    "Array index must be an integer"
                )

            try:
                array[index] = value
            except (IndexError, TypeError):
                raise InterpreterError("Invalid array index")
            return

        raise InterpreterError("Invalid assignment target")

    def call_function(self, name, arguments):
        if name not in self.functions:
            raise InterpreterError(
                f"Function '{name}' is not defined"
            )

        function_info = self.functions[name]
        definition = function_info["definition"]

        parameters = definition["parameters"]

        if len(arguments) != len(parameters):
            raise InterpreterError(
                f"Function '{name}' expects {len(parameters)} "
                f"arguments, got {len(arguments)}"
            )

        local_environment = Environment()

        for parameter, argument in zip(parameters, arguments):
            local_environment.define(parameter, argument)

        budget = function_info["budget_bytes"]
        memory_started = budget is not None

        if memory_started:
            self.memory.enter_function(name, budget)

        try:
            self.execute(
                definition["body"], local_environment
            )
        except ReturnSignal as signal:
            return signal.value
        finally:
            if memory_started:
                self.memory.exit_function()

        return None

    def format_value(self, value):
        if value is True:
            return "true"

        if value is False:
            return "false"

        if value is None:
            return "null"

        if isinstance(value, float) and value.is_integer():
            return str(int(value))

        return str(value)
