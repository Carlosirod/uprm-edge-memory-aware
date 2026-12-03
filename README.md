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

## Memory Manager

The Memory Manager tracks array allocations independently
for each function call.

### Memory Model

- Integer: 4 bytes per element.
- Float: 4 bytes per element.
- 1 KB: 1024 bytes.
- Boolean and string arrays are not counted.

### Implementation

- Tracks memory allocations in bytes.
- Maintains independent memory scopes for function calls.
- Supports nested and recursive function calls.
- Releases tracked memory when a function call ends.
- Preserves memory budget validation.
- Handles invalid array sizes.
- Converts supported memory units into bytes.
- Validates array allocations against function memory budgets.
- Accepts allocations within or equal to the budget.
- Rejects allocations exceeding the budget.
- Maintains independent budgets for nested and recursive calls.
- Releases tracked memory after function completion.
- Reports detailed memory violations to stderr with exit code 1.

## Memory Budget Enforcement

UEDGE enforces independent memory budgets for functions
annotated with `@memory`.

### Running Tests

```bash
python -m unittest discover -s tests/memory -v
```

Includes 14 memory budget tests and 12 Memory Manager tests.

All 149 project tests passed successfully.

### Interface

- `enter_function()`: Creates a new memory scope.
- `calculate_array_size()`: Calculates array size in bytes.
- `allocate_array()`: Registers an array allocation.
- `current_usage()`: Returns current tracked memory usage.
- `exit_function()`: Releases the function's tracked memory.

### Running Memory Manager Tests

Run the following command from the project root:

    python -m unittest discover -s tests/memory -v

The Memory Manager includes 12 unit tests covering
allocation tracking, memory release, independent function calls,
nested calls, recursion, and invalid allocations.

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
