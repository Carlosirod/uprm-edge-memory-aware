# UPRM-Edge - Memory-Aware

## Project Overview

This project develops the UEDGE programming language for Track A (Memory-Aware).

## Team Members

- Carlos Rodriguez
- William Colon
- Bryan Vargas

## Project Structure

- `src/`: Source code for the language implementation.
- `tests/`: UEDGE test programs and integration tests.
- `your_interpreter.py`: Command-line entry point for executing UEDGE programs.
- `requirements.txt`: Project dependencies.

## Sample Memory Model

- int: 4 bytes
- float: 4 bytes

## Testing

The project includes integration tests to verify that the main UEDGE components work together correctly.

### Running Integration Tests

From the project root directory, execute:

```bash
python -m unittest discover -s tests/integration -p "test_*.py" -v
```

This command discovers and executes all integration test files.

### Integration Test Coverage

The integration test suite covers:

- **CLI Execution:** Valid programs, invalid programs, missing arguments, and nonexistent files.
- **Lexer and Parser:** Keywords, numbers, operators, comments, variable declarations, function definitions, and syntax errors.
- **Interpreter Execution:** Variable declarations, arithmetic operations, conditionals, loops, function calls, recursion, and division by zero.
- **Memory Management:** Array allocations, multiple allocations, and memory budget enforcement.
- **Valid UEDGE Programs:** Execution of the provided valid core programs.
- **Invalid UEDGE Programs:** Detection of lexical errors, malformed strings, missing semicolons, unbalanced braces, malformed memory annotations, and missing parentheses.
- **Memory Track Programs:** Execution of programs within and beyond their declared memory budgets.

### Expected Results

The integration test suite currently contains 42 tests.

All tests should pass when the implementation behaves as expected.

Valid programs should execute successfully and produce the expected output. Invalid programs should report meaningful errors and return a non-zero exit code. Programs that exceed their memory budget should report a memory violation without executing unreachable statements.
