*This project has been created as part of the 42 curriculum by lhutter.*

# Call Me Maybe

## Description

**Algorithm explanation:** `Model.py` loads the function definitions and test prompts, then uses a small language model to select a function and extract its parameters. For the function name, it builds a set of token IDs used by the available names and limits every next-token choice to those tokens. It only stops when the generated name matches a complete function name. For parameters, it also controls the generated structure: the code supplies parameter names, braces, quotes, and colons, while the model chooses the values. It then converts the generated text into a Python dictionary.

**Design decisions:** Pydantic models check the JSON data before generation. `Functions` requires valid `fn_*` names, descriptions, and parameter type fields; `Available` checks that every task has a prompt of at least five characters. Each output keeps the original prompt and adds the selected `name` and extracted `parameter` values. The project uses greedy decoding, which means it always chooses the highest-logit allowed token instead of sampling randomly. Integer parameters are converted to floats before the result is written.

**Performance analysis:** The implementation is fast to use because the model runs locally and does not need a separate API request. Speed depends mainly on the model device, the number of available functions, and the number of parameter tokens. Function selection is reliable for names that follow the constrained token search, and parameter keys are also constrained. Parameter values are only as reliable as the model's understanding of the prompt; uncommon names, punctuation, and complex regular expressions may require more accurate prompt handling or additional tests.

**Challenges faced:** The main challenge is that ordinary language-model output is not always valid JSON. The parameter generator controls names and punctuation, but values can still end before a closing brace or contain unexpected text. It also has to account for tokenization, since function names and parameter names may require several token IDs. Integer values need a separate conversion because JSON numbers may be integers or floats. These issues are handled with Pydantic validation, allowed-token filtering, fixed JSON structure, and the parameter conversion at the end of `generate_json`.

**Testing strategy:** The implementation is checked with the default function definitions and prompts in `data/input/`, and the generated JSON is written to `data/output/function_calls.json`. The project uses `make lint` for Flake8 and Mypy checks, and `make lint-strict` for stricter type checking. Adding a small function or prompt and running `make run` is used to confirm that function-name selection and parameter extraction still work.

## Instructions

#### Make instructions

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

#### AI Disclosure

AI was used to assist in the creation of this README file. It was not used to assist in creating the source code of this project.

#### Websites used

https://python-academy.org/en/handbook/json.dump
https://docs.python.org/3.11/library/json.html#module-json
https://www.w3schools.com/python/ref_func_eval.asp
https://qwen.readthedocs.io/en/latest/framework/function_call.html
https://pydantic.dev/docs/validation/latest/get-started/
https://stackoverflow.com/questions/2474015/getting-the-index-of-the-returned-max-or-min-item-using-max-min-on-a-list
https://dev.to/nareshnishad/day-40-constrained-decoding-with-llms-4368
https://medium.com/@albersj66/part-6-implementing-constrained-decoding-for-phi-3-vision-2c72a1be6a17
https://docs.astral.sh/uv/concepts/projects/init/
