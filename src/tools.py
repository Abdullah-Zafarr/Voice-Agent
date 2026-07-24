"""
src/tools.py — Tool definitions callable by the LLM agent.

Tools follow the OpenAI / Groq function-calling schema.
"""

import json
import math
import datetime


# ─── Tool Implementations ───────────────────────────────────

def get_current_time() -> str:
    """Return the current date and time."""
    now = datetime.datetime.now()
    return now.strftime("The current date and time is %A, %B %d %Y at %I:%M %p.")


def calculate(expression: str) -> str:
    """
    Safely evaluate a mathematical expression.
    Supports basic arithmetic and common math functions.
    """
    # Allowlist of safe names
    safe_namespace = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    safe_namespace["abs"] = abs
    safe_namespace["round"] = round
    try:
        result = eval(expression, {"__builtins__": {}}, safe_namespace)  # noqa: S307
        return f"The result of {expression} is {result}."
    except Exception as e:
        return f"Could not evaluate '{expression}': {e}"


# ─── Tool Registry ──────────────────────────────────────────

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": (
                "Evaluate a mathematical expression. "
                "Supports arithmetic and Python math functions like sqrt, sin, cos, log, etc."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "A valid Python math expression, e.g. '2 ** 10' or 'sqrt(144)'",
                    }
                },
                "required": ["expression"],
            },
        },
    },
]


def dispatch_tool(name: str, args: dict) -> str:
    """Route a tool call from the LLM to the correct function."""
    if name == "get_current_time":
        return get_current_time()
    elif name == "calculate":
        return calculate(args.get("expression", ""))
    else:
        return f"Unknown tool: {name}"
