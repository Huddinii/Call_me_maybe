*This project has been created as part of the 42 curriculum by lhutter.*

# NAME

## Description

Algorithm explanation: Describe your constrained decoding approach in detail
Design decisions: Explain key choices in your implementation
Performance analysis: Discuss accuracy, speed, and reliability of your solution
Challenges faced: Document difficulties encountered and how you solved them
Testing strategy: Describe how you validated your implementation
Example usage: Provide clear examples of running your program

## Instructions

### Make instructions
From the project root, install dependencies:

```bash
make install
```

The project can be launched with either of the following commands:

```bash
make run
```
or

```bash
make debug
```
debug uses the python debugger to allow going through the project step by step.

The following parameters can be used to change the function definitions, the tasks and the output file in that order:
```bash
FUNCTIONS ?= data/input/functions_definition.json
INPUT ?= data/input/function_calling_tests.json
OUTPUT ?= data/output/function_calls.json
```
To use files other than the default use:
```bash
make run FUNCTIONS=<path/to/file> INPUT=<path/to/file> OUTPUT=<path/to/file>
```

The project can be cleaned up with:
```bash
make clean
```
The project can be linted using flake8 and mypy or mypy --strict with:
```bash
make lint

make lint-strict
```

## Resources

