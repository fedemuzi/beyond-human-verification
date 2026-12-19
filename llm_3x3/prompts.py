"""Prompt templates for the 3x3 LLM harness (diagnostic R and repository C)."""
import inspect
import more_itertools as mi

R_SYSTEM = (
    "You are solving a pure-Python programming task. Use ONLY the Python standard library "
    "and built-ins. Do NOT import more_itertools or any third-party library. "
    "Define exactly one function named solve(xs) that takes a list of integers and returns the result. "
    "Return lists (not generators) for sequence outputs. "
    "Reply with a single Python code block and nothing else."
)

C_SYSTEM = (
    "You are solving a Python task using the more_itertools library. "
    "You may ONLY use the more_itertools functions listed in the catalog below (plus the Python standard library). "
    "Using any more_itertools function that is not in the catalog is not allowed. "
    "Your solution must actually call at least one function from the catalog. "
    "Define exactly one function named solve(xs) that takes a list of integers and returns the result. "
    "Return lists (not generators) for sequence outputs. "
    "Reply with a single Python code block and nothing else."
)


def _examples(task):
    lines = []
    for ex in task["train_examples"]:
        lines.append("  solve(" + repr(ex["input"]) + ") == " + repr(ex["output"]))
    return "\n".join(lines)


def build_r_prompt(task):
    user = (
        "Task " + task["id"] + ": " + task["spec"] + "\n\n"
        "Examples:\n" + _examples(task) + "\n\n"
        "Write def solve(xs): in pure Python."
    )
    return R_SYSTEM, user


def catalog_text(function_names):
    """Exact signatures + docstrings of the allowed functions for this M level."""
    blocks = []
    for name in function_names:
        obj = getattr(mi, name)
        try:
            sig = str(inspect.signature(obj))
        except (TypeError, ValueError):
            sig = "(...)"
        doc = inspect.getdoc(obj) or ""
        blocks.append("### " + name + sig + "\n" + doc)
    return "\n\n".join(blocks)


def build_c_prompt(task, function_names, m_label):
    user = (
        "Allowed more_itertools catalog for memory level " + m_label + " ("
        + str(len(function_names)) + " functions). Import them with: from more_itertools import <names>.\n\n"
        + catalog_text(function_names)
        + "\n\n----- END OF CATALOG -----\n\n"
        + "Task " + task["id"] + ": " + task["spec"] + "\n\n"
        + "Examples:\n" + _examples(task) + "\n\n"
        + "Write def solve(xs): using at least one function from the catalog above."
    )
    return C_SYSTEM, user
