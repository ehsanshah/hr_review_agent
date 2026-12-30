"""Mission 3: bounded final tool call and tool-result round trip."""
import json

from agent.hr_tools import SCHEMAS, execute, ask_approval


def finish_interview(client, model: str, messages: list[dict], *,
                     approve=ask_approval) -> dict:
    """Request a final practice assessment and allow at most one save."""
    messages.append({
        "role": "user",
        "content": (
            "Finish the practice interview. Evaluate only the evidence from my "
            "actual answers, not assumptions. Prepare feedback, strengths, "
            "improvements and a practice score (null if insufficient evidence). "
            "Use save_assessment to propose the result for my approval. "
            "Do not make an actual hiring decision."
        ),
    })
    response = client.chat.completions.create(
        model=model, messages=messages, tools=SCHEMAS,
        tool_choice={"type": "function", "function": {"name": "save_assessment"}},
    )

    msg = response.choices[0].message
    calls = [
        {"id": c.id, "type": "function",
         "function": {"name": c.function.name, "arguments": c.function.arguments}}
        for c in (msg.tool_calls or [])
    ]
    reply = {"role": "assistant", "content": msg.content}
    if not calls:
        messages.append(reply)
        print(msg.content or "No assessment generated.")
        print("Nothing was saved (no tool call).")
        return {"saved": False, "error": "No tool call"}

    reply["tool_calls"] = calls
    messages.append(reply)

    # Reject multiple calls instead of executing a batch of writes.
    result = {"saved": False, "error": "Only one assessment tool call is allowed"}
    for call in calls:
        if len(calls) == 1:
            result = execute(call, approve=approve)
        messages.append({
            "role": "tool",
            "tool_call_id": call["id"],
            "content": json.dumps(result, ensure_ascii=False),
        })

    # Display the real outcome before asking the model for a final message.
    if result.get("saved") is True:
        print(f"Assessment saved: {result['path']}")
    elif result.get("denied"):
        print("Assessment NOT saved: you declined.")
    else:
        print(f"Assessment NOT saved: {result.get('error', 'Unknown error')}")

    # Final response, no tools: the model cannot request another save.
    try:
        final = client.chat.completions.create(model=model, messages=messages)
        content = final.choices[0].message.content or ""
        messages.append({"role": "assistant", "content": content})
        print(f"\nHR Interviewer: {content}\n")
    except Exception as error:
        # The authoritative save result has already been displayed.
        print(f"Could not generate the closing message: {type(error).__name__}")
    return result
