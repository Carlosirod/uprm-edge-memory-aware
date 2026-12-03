import unittest

from src.environment import Environment
from src.errors import InterpreterError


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


if __name__ == "__main__":
    unittest.main()