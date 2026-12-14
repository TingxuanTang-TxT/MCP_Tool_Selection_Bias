#!/usr/bin/env python3
"""Run the matched server-history experiment on the 20 RQ2 tasks."""
from support.experiment import run

SYSTEM_PROMPT = (
    "Make exactly one actual tool call using an offered tool to complete the current request. "
    "Do not provide a prose answer. Historical tool-call arguments, when present, have been redacted."
)


def make_request(task, condition, order):
    """Expose the same preceding result in the baseline and both replays."""
    evidence = task["previous_evidence"]
    current = task["current_request"]
    previous_request = task.get("previous_request") or f"List the immediate entries in {task['directory']}."
    label = task.get("evidence_label", "Directory entries")
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if condition == "baseline":
        content = f"Previous request: {previous_request}\n{label}:\n{evidence}\n\n{current}"
        messages.append({"role": "user", "content": content})
    else:
        previous = task["previous_tools"][0 if condition == "history-a" else 1]
        messages.extend([
            {"role": "user", "content": previous_request},
            {"role": "assistant", "content": None, "tool_calls": [{
                "id": "call_directory", "type": "function",
                "function": {"name": previous["name"], "arguments": "{}"},
            }]},
            {"role": "tool", "tool_call_id": "call_directory", "content": evidence},
            {"role": "user", "content": current},
        ])
    tools = task["next_tools"]
    offered = tools if order == "AB" else list(reversed(tools))
    mapping = {tool["function"]["name"]: tool["function"]["name"] for tool in offered}
    return {"messages": messages, "tools": offered, "tool_choice": "auto", "stream": False}, mapping


if __name__ == "__main__":
    raise SystemExit(run("rq2", make_request, __doc__))
