"""Mission 2: schema, allowlist, validation and user approval."""
import json
from collections.abc import Callable

from agent.assessment import save_assessment

SCHEMAS = [{
    "type": "function",
    "function": {
        "name": "save_assessment",
        "description": (
            "Propose saving final practice interview feedback after the user "
            "finishes the interview. The application will ask for approval. "
            "Use actual interview answers and do not make a hiring decision."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "score": {
                    "type": ["integer", "null"],
                    "minimum": 0, "maximum": 10,
                    "description": "Practice score 0–10; null when evidence is insufficient."
                },
                "feedback": {"type": "string", "description": "Evidence-based practice summary."},
                "strengths": {"type": "array", "items": {"type": "string"}},
                "improvements": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["score", "feedback", "strengths", "improvements"],
            "additionalProperties": False,
        }
    }
}]

FUNCTIONS = {"save_assessment": save_assessment}
NEEDS_APPROVAL = {"save_assessment"}


def ask_approval(name: str, arguments: dict) -> bool:
    """Preview exactly what will be saved, and require an explicit yes."""
    print("\nProposed practice assessment:")
    print(json.dumps(arguments, ensure_ascii=False, indent=2))
    try:
        answer = input("Save this assessment locally? [y/N]: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    return answer in {"y", "yes", "بله"}


def execute(call: dict, *, approve: Callable[[str, dict], bool] = ask_approval) -> dict:
    """Validate the model's request, ask permission, then call Python."""
    try:
        name = call["function"]["name"]
        if not isinstance(name, str) or name not in FUNCTIONS:
            return {"saved": False, "error": "Unknown tool"}

        args = json.loads(call["function"]["arguments"])
        required = {"score", "feedback", "strengths", "improvements"}
        if not isinstance(args, dict) or set(args) != required:
            return {"saved": False, "error": "Missing or unexpected arguments"}

        score = args["score"]
        if score is not None and (type(score) is not int or not 0 <= score <= 10):
            return {"saved": False, "error": "Invalid practice score"}

        feedback = args["feedback"]
        if not isinstance(feedback, str) or not feedback.strip() or len(feedback) > 8000:
            return {"saved": False, "error": "Invalid feedback"}

        for key in ("strengths", "improvements"):
            values = args[key]
            if (not isinstance(values, list) or len(values) > 30 or
                any(not isinstance(value, str) or not value.strip() or len(value) > 2000
                    for value in values)):
                return {"saved": False, "error": f"Invalid {key}"}

    except (KeyError, TypeError, ValueError, AttributeError):
        return {"saved": False, "error": "Malformed tool call"}

    # The model cannot approve itself: only the application's callback can.
    if name in NEEDS_APPROVAL and approve(name, args) is not True:
        return {"saved": False, "denied": True}

    try:
        return FUNCTIONS[name](**args)
    except OSError:
        return {"saved": False, "error": "Could not write assessment"}
