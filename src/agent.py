"""
src/agent.py — LLM Agent powered by Groq (LLaMA 3.3) with tool-calling support.
"""

import json
from groq import Groq
from config import GROQ_API_KEY, LLM_MODEL, SYSTEM_PROMPT, MAX_HISTORY_TURNS
from src.tools import TOOLS, dispatch_tool


def ask_agent(user_text: str, history: list[dict]) -> tuple[str, list[dict]]:
    """
    Send a user message to the LLM agent and get a text response.
    Handles tool calls internally and appends to conversation history.

    Args:
        user_text: The transcribed user speech.
        history:   Conversation history (list of message dicts — mutated in-place).

    Returns:
        (response_text, updated_history)
    """
    client = Groq(api_key=GROQ_API_KEY)

    # Append the new user turn
    history.append({"role": "user", "content": user_text})

    # Trim history to avoid hitting context limits
    _trim_history(history)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
    # ── Agentic loop: keep running until no more tool calls ──
    while True:
        try:
            response = client.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.0,
            )
        except Exception as e:
            if "tool_use_failed" in str(e) or "Failed to call a function" in str(e):
                print(f"⚠️ Tool calling failed: {e}. Falling back to text-only completion.")
                response = client.chat.completions.create(
                    model=LLM_MODEL,
                    messages=messages,
                    temperature=0.7,
                )
            else:
                raise e

        msg = response.choices[0].message

        # Add assistant message (may contain tool_calls) to conversation
        messages.append(msg)

        if not msg.tool_calls:
            # No tool calls — we have the final answer
            final_text = msg.content or "I couldn't generate a response. Please try again."
            history.append({"role": "assistant", "content": final_text})
            return final_text, history

        # ── Handle tool calls ────────────────────────────────
        for tool_call in msg.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments or "{}")
            result = dispatch_tool(fn_name, fn_args)
            print(f"   🛠️  Tool called: {fn_name}({fn_args}) → {result}")

            # Feed tool result back into the conversation
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                }
            )


def _trim_history(history: list[dict]) -> None:
    """Keep only the last MAX_HISTORY_TURNS user+assistant pairs."""
    max_msgs = MAX_HISTORY_TURNS * 2
    if len(history) > max_msgs:
        del history[: len(history) - max_msgs]
