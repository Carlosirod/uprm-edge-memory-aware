
import sys

from src.parser import parse
from src.lexer import LanguageError
from src.interpreter import Interpreter
from src.errors import InterpreterError


def main():
    if len(sys.argv) != 2:
        print(
            "Usage: python your_interpreter.py <source_file>",
            file=sys.stderr
        )
        return 1

    filename = sys.argv[1]

    try:
        with open(filename, "r", encoding="utf-8") as source_file:
            source = source_file.read()

        program = parse(source)

        interpreter = Interpreter()
        interpreter.run(program)

        return 0

    except LanguageError as error:
        print(f"Parse error: {error}", file=sys.stderr)
        return 1

    except InterpreterError as error:
        print(f"Runtime error: {error}", file=sys.stderr)
        return 1

    except OSError as error:
        print(f"File error: {error}", file=sys.stderr)
        return 1

    except Exception as error:
        print(f"Runtime error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
