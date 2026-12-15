from pydantic import BaseModel, ConfigDict, Field, model_validator
from llm_sdk import Small_LLM_Model
from typing import Any
import json


class Functions(BaseModel):
    """The possible functions pulled from JSON."""
    name: str = Field(pattern=r"^fn_[a-zA-Z0-9_]+$")
    description: str = Field(min_length=1)
    parameters: dict[str, dict[str, str]]
    returns: dict[str, str]

    @model_validator(mode='after')
    def validate_func(self) -> "Functions":
        """Validates the functions"""
        for p in self.parameters.values():
            if "type" not in p.keys():
                raise ValueError(f"Parameter {p}: Missing 'type' field")
        return self


class Available(BaseModel):
    """Stores all the Tasks, Functions and outputs. Uses a provided LLM
    Model to produce output."""
    model_config = ConfigDict(arbitrary_types_allowed=True)

    tasks: list[dict[str, str]]
    functions: list[Functions]
    llm: Small_LLM_Model
    out_path: str
    out: list[dict[str, Any]] = []

    @model_validator(mode='after')
    def validate_tasks(self) -> "Available":
        """Validates the provided tasks."""
        for t in self.tasks:
            if "prompt" not in t.keys():
                raise ValueError(f"Task {t}: Missing 'prompt' field.")
            if len(t["prompt"]) < 5:
                raise ValueError(f"Task {t}: Prompt too short.")
        return self

    def __str__(self) -> str:
        """Prints the stored functions when using str() on instance
        of the class."""
        func = ""
        for f in self.functions:
            func = func + str(vars(f)) + "\n"
        return str(self.tasks) + "\n" + str(func)

    def generate_json(self) -> None:
        """Generates a output dictionary that can be turned to JSON."""
        for t in self.tasks:
            result: dict[str, Any] = {"prompt": t['prompt']}
            prompt = ("Rule: Choose the best matching function and extract its"
                      " arguments. Answer exclusively with the matching"
                      " function name or parameter. Always use proper regex"
                      " sets when required. For replacement, if asked for a"
                      " character, output only that character."
                      "\nAvailable functions:"
                      f"{json.dumps([vars(f) for f in self.functions])}"
                      f"\nTask: {t['prompt']}\n")
            prompt, name = self.get_name(prompt)
            result.update(name)
            parameter = self.get_parameters(
                    prompt, t,
                    [f for f in self.functions if f.name == result["name"]][0])
            result.update({"parameter": parameter})
            self.out.append(result)
            for p in result["parameter"].keys():
                if type(result["parameter"][p]) is int:
                    result["parameter"].update(
                            {p: float(result["parameter"][p])})

    def print_out(self) -> None:
        """Prints the out dictionary to a file."""
        try:
            with open(self.out_path, "w") as f:
                json.dump(self.out, f, indent=4)
        except PermissionError as e:
            print(e)
        except FileNotFoundError as e:
            print(e)

    def get_name(self, prompt: str) -> tuple[str, dict[str, str]]:
        """Finds the correct function name from the provided prompt."""
        # encode function names
        mask: set[int] = set()
        funcs = []
        out_ids = []
        for f in self.functions:
            ids = self.llm.encode(f.name)[0].tolist()
            mask = mask.union(ids)
            funcs.append(ids)
        maxlen = 0
        for f in funcs:
            if len(f) > maxlen:
                maxlen = len(f)
        prompt = prompt + "Name: "
        in_ids = self.llm.encode(prompt)[0].tolist()
        # compare next logit to function name ids
        for i in range(maxlen):
            logits = self.llm.get_logits_from_input_ids(in_ids)
            filtered = [logits[x] for x in mask]
            next = logits.index(max(filtered))
            while len(filtered) > 0:
                options = [x for x in funcs if i < len(x) and x[i] == next]
                # add result to list if compare is true
                if len(options) == 0:
                    filtered.remove(logits[next])
                    next = logits.index(max(filtered))
                else:
                    break
            # update prompt with next id
            out_ids.append(next)
            in_ids.append(next)
            if out_ids in funcs:
                break
        # return final prompt and result
        return (self.llm.decode(in_ids), {"name": self.llm.decode(out_ids)})

    def get_parameters(self, prompt: str, task: dict[str, str],
                       func: Functions) -> dict[str, Any]:
        """Finds the function parameters from the provided prompt."""
        out = []
        if len(func.parameters) == 0:
            return {}
        constraints = [(1, self.llm.encode("{\"")[0].tolist())]
        for i, para in enumerate(func.parameters):
            if i > 0:
                constraints.append((1, self.llm.encode("\"")[0].tolist()))
            para_ids = self.llm.encode(para + "\"")[0].tolist()
            constraints.append((len(para_ids), para_ids))
            constraints.append((1, self.llm.encode(":")[0].tolist()))
            constraints.append((50, None))
        prompt = prompt + "\nUse the following structure:\n"
        prompt = prompt + "{<parameter>: <value>[, <parameter>: <value>[...]]}"
        prompt = prompt + "\nParameters:\n"
        in_ids = self.llm.encode(prompt)[0].tolist()
        for c in constraints:
            for _ in range(c[0]):
                logits = self.llm.get_logits_from_input_ids(in_ids)
                if c[1] is not None:
                    filtered = [logits[x] for x in c[1]]
                    next = logits.index(max(filtered))
                else:
                    next = logits.index(max(logits))
                in_ids.append(next)
                out.append(next)
                if (self.llm.decode(next).find(",") != -1 or
                        self.llm.decode(next).find("}") != -1):
                    break
        return eval(self.llm.decode(out))
