import unittest

from src.environment import Environment
from src.errors import InterpreterError
from src.interpreter import Interpreter


class TestEnvironment(unittest.TestCase):

    def test_declare_and_get(self):
        env = Environment()
        env.define("x", 10)

        self.assertEqual(env.get("x"), 10)

    def test_assign(self):
        env = Environment()
        env.define("x", 10)
        env.assign("x", 20)

        self.assertEqual(env.get("x"), 20)

    def test_nested_scope(self):
        parent = Environment()
        parent.define("x", 10)

        child = parent.create_child()
        child.define("y", 20)

        self.assertEqual(child.get("x"), 10)
        self.assertEqual(child.get("y"), 20)

    def test_parent_update(self):
        parent = Environment()
        parent.define("x", 10)

        child = parent.create_child()
        child.assign("x", 30)

        self.assertEqual(parent.get("x"), 30)

    def test_scope_isolation(self):
        parent = Environment()
        child = parent.create_child()
        child.define("secret", 50)

        with self.assertRaises(InterpreterError):
            parent.get("secret")

    def test_variable_shadowing(self):
        parent = Environment()
        parent.define("x", 10)

        child = parent.create_child()
        child.define("x", 25)

        self.assertEqual(child.get("x"), 25)
        self.assertEqual(parent.get("x"), 10)

    def test_undefined_variable(self):
        env = Environment()

        with self.assertRaisesRegex(
            InterpreterError, "not defined"
        ):
            env.get("missing")

    def test_undefined_assignment(self):
        env = Environment()

        with self.assertRaises(InterpreterError):
            env.assign("missing", 10)

    def test_duplicate_declaration(self):
        env = Environment()
        env.define("x", 10)

        with self.assertRaises(InterpreterError):
            env.define("x", 20)

    def test_interpreter_block_scope(self):
        interpreter = Interpreter()

        statements = [
            {
                "type": "let",
                "name": "x",
                "value": {"type": "literal", "value": 10},
            },
            {
                "type": "block",
                "statements": [
                    {
                        "type": "let",
                        "name": "y",
                        "value": {"type": "literal", "value": 20},
                    },
                    {
                        "type": "assignment",
                        "target": {"type": "variable", "name": "x"},
                        "value": {"type": "literal", "value": 15},
                    },
                ],
            },
        ]

        interpreter.run(statements)

        self.assertEqual(interpreter.global_environment.get("x"), 15)

        with self.assertRaises(InterpreterError):
            interpreter.global_environment.get("y")

    def test_function_scope(self):
            interpreter = Interpreter()

            statements = [
                {
                    "type": "function",
                    "name": "example",
                    "parameters": [],
                    "body": {
                        "type": "block",
                        "statements": [
                            {
                                "type": "let",
                                "name": "local",
                                "value": {"type": "literal", "value": 42},
                            }
                        ],
                    },
                },
                {
                    "type": "call",
                    "name": "example",
                    "arguments": [],
                },
            ]

            interpreter.run(statements)

            with self.assertRaises(InterpreterError):
                interpreter.global_environment.get("local")

    def test_while_scope(self):
            interpreter = Interpreter()

            statements = [
                {
                    "type": "let",
                    "name": "x",
                    "value": {"type": "literal", "value": 0},
                },
                {
                    "type": "while",
                    "condition": {
                        "type": "binary",
                        "operator": "<",
                        "left": {"type": "variable", "name": "x"},
                        "right": {"type": "literal", "value": 3},
                    },
                    "body": {
                        "type": "block",
                        "statements": [
                            {
                                "type": "let",
                                "name": "temporary",
                                "value": {"type": "literal", "value": 10},
                            },
                            {
                                "type": "assignment",
                                "target": {"type": "variable", "name": "x"},
                                "value": {
                                    "type": "binary",
                                    "operator": "+",
                                    "left": {"type": "variable", "name": "x"},
                                    "right": {"type": "literal", "value": 1},
                                },
                            },
                        ],
                    },
                },
            ]

            interpreter.run(statements)

            self.assertEqual(interpreter.global_environment.get("x"), 3)

            with self.assertRaises(InterpreterError):
                interpreter.global_environment.get("temporary")

    def test_for_scope(self):
            interpreter = Interpreter()

            statements = [
                {
                    "type": "let",
                    "name": "total",
                    "value": {"type": "literal", "value": 0},
                },
                {
                    "type": "for",
                    "initial": {
                        "type": "let",
                        "name": "i",
                        "value": {"type": "literal", "value": 0},
                    },
                    "condition": {
                        "type": "binary",
                        "operator": "<",
                        "left": {"type": "variable", "name": "i"},
                        "right": {"type": "literal", "value": 3},
                    },
                    "update": {
                        "type": "assignment",
                        "target": {"type": "variable", "name": "i"},
                        "value": {
                            "type": "binary",
                            "operator": "+",
                            "left": {"type": "variable", "name": "i"},
                            "right": {"type": "literal", "value": 1},
                        },
                    },
                    "body": {
                        "type": "block",
                        "statements": [
                            {
                                "type": "assignment",
                                "target": {"type": "variable", "name": "total"},
                                "value": {
                                    "type": "binary",
                                    "operator": "+",
                                    "left": {"type": "variable", "name": "total"},
                                    "right": {"type": "literal", "value": 1},
                                },
                            }
                        ],
                    },
                },
            ]

            interpreter.run(statements)

            self.assertEqual(interpreter.global_environment.get("total"), 3)

            with self.assertRaises(InterpreterError):
                interpreter.global_environment.get("i")


if __name__ == "__main__":
    unittest.main()