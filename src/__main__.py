from llm_sdk import Small_LLM_Model
from pydantic import ValidationError
import json
import argparse
from .Model import Available


parser = argparse.ArgumentParser()
parser.add_argument('--functions_definition', nargs='?')
parser.add_argument('--input', nargs='?')
parser.add_argument('--output', nargs='?')
args = parser.parse_args()
try:
    with open(args.input) as t:
        tasks = json.load(t)
    with open(args.functions_definition) as f:
        functions = json.load(f)
    llm = Small_LLM_Model()
    m = Available(tasks=tasks, functions=functions, llm=llm,
                  out_path=args.output)
except FileNotFoundError as e:
    print(e)
except json.decoder.JSONDecodeError as e:
    print(e)
except ValidationError as e:
    print(e)
except PermissionError as e:
    print(e)
else:
    m.generate_json()
    m.print_out()
