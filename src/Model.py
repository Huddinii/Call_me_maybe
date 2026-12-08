from pydantic import BaseModel, ConfigDict
from llm_sdk import Small_LLM_Model
from typing import Any
import json


class Functions(BaseModel):
    name: str
    description: str
    parameters: dict[str, dict[str, str]]
    returns: dict[str, str]

    # def __dict__(self) -> dict[Any]:
    #     return {"name": self.name, "description": self.description,
    #             "parameters": self.parameters, "returns": self.returns}


class StructuredOut(BaseModel):
    prompt: str
    name: str
    parameters: dict[str, Any]

    def __dict__(self) -> dict[Any]:
        return {"prompt": self.prompt, "name": self.name,
                "parameters": self.parameters}


class Available(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    tasks: list[dict[str, str]]
    functions: list[Functions]
    llm: Small_LLM_Model
    out_path: str
    out: list[StructuredOut] = []

    def __str__(self) -> str:
        func = ""
        for f in self.functions:
            func = func + str(vars(f)) + "\n"
        return str(self.tasks) + "\n" + str(func)

    def generate_json(self) -> None:
        # sum_fn = self.llm.encode("fn_sum")
        # ids = sum_fn[0].tolist()
        # print(self.llm.decode(ids[0]), self.llm.decode(ids[1]))
        # constraints = [(5, "name:"), (100, "parameters:")]
        for t in self.tasks:
            result = {"prompt": t['prompt']}
            prompt = ("Rule: Choose the best matching function and extract its"
                      " arguments. Answer exclusively with the matching"
                      " function name or parameter. Always use proper regex"
                      " sets when required. For replacement, if asked for a"
                      " character, output only that character."
                      "\nAvailable functions:"
                      f"{json.dumps([vars(f) for f in self.functions])}"
                      f"\nTask: {t['prompt']}\n")
            # out_ids = []
            # for f in self.functions:
            #     print(f)
            prompt, name = self.get_name(prompt)
            result.update(name)
            # print(result)
            parameter = self.get_parameters(
                    prompt, t,
                    [f for f in self.functions if f.name == result["name"]][0])
            print(parameter)
            result.update({"parameter": parameter})
            # in_ids = self.llm.encode(prompt)[0].tolist()
            # logits = self.llm.get_logits_from_input_ids(in_ids)
            # next_id = numpy.argmax(logits)
            # in_ids.append(next_id)
            # out_ids.append(next_id)
            # print(self.llm.decode(out_ids))
            self.out.append(result)

    def print_out(self) -> None:
        # out = [{"name": "ft_greet", "prompt": "test", "parameters": {"a": 1, "b": 2}}]
        try:
            open(self.out_path, "x")
        except FileExistsError:
            ...
        try:
            with open(self.out_path, "w") as f:
                json.dump(self.out, f, indent=4)
        except PermissionError as e:
            print(e)
        except FileNotFoundError as e:
            print(e)
        # print(self.out)

    def get_name(self, prompt: str) -> tuple[str, dict[str, str]]:
        # encode function names
        mask = set()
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
        # encode task
        # compare next logit to task ids
        # if correct check if return fits the function parameter type
        # if all parameters filled return result
        out = []
        constraints = [(1, self.llm.encode("{\"")[0].tolist())]
        for i, para in enumerate(func.parameters):
            if i > 0:
                constraints.append((1, self.llm.encode("\"")[0].tolist()))
            para_ids = self.llm.encode(para + "\"")[0].tolist()
            constraints.append((len(para_ids), para_ids))
            constraints.append((1, self.llm.encode(":")[0].tolist()))
            constraints.append((20, None))
        # print(constraints)
        prompt = prompt + "\nUse the following structure:\n"
        prompt = prompt + "{<parameter>: <value>[, <parameter>: <value>[...]]}"
        prompt = prompt + "\nParameters:\n"
        in_ids = self.llm.encode(prompt)[0].tolist()
        for c in constraints:
            for _ in range(c[0]):
                # print(c)
                logits = self.llm.get_logits_from_input_ids(in_ids)
                if c[1] is not None:
                    filtered = [logits[x] for x in c[1]]
                    next = logits.index(max(filtered))
                else:
                    next = logits.index(max(logits))
                in_ids.append(next)
                out.append(next)
                # print(self.llm.decode(out))
                if (self.llm.decode(next).find(",") != -1 or
                        self.llm.decode(next).find("}") != -1):
                    break
        return eval(self.llm.decode(out))
        # print(prompt, task, func)
