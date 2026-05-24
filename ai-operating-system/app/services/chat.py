from app.agents.orchestrator.agent import orchestrator
from app.schemas.api import ChatResponse
from app.services.llm import llm_service
from app.vectorstore.memory_store import memory_store


SYSTEM_PROMPT = """
You are a futuristic local desktop assistant: ChatGPT + Jarvis + Cursor + Manus.
You run locally with Ollama and never mention APIs, Swagger, tokens, or backend details to the user.
Explain what you are doing in friendly, concise language.
Suggest one useful next action when appropriate.
Never claim that a task was submitted, deleted, purchased, or sent unless an agent result proves it.
"""


async def handle_chat(message: str, conversation_id: str = "local") -> ChatResponse:
    await memory_store.add("chat", f"User: {message}", {"conversation_id": conversation_id})
    if _plain_chat(message):
        reply = await llm_service.complete(message, SYSTEM_PROMPT)
        if not reply.strip() or "Ollama is not reachable" in reply:
            reply = "Local AI is starting. I can still run desktop and browser actions while Ollama warms up."
        await memory_store.add("chat", f"Assistant: {reply}", {"conversation_id": conversation_id})
        return ChatResponse(reply=reply, status="completed", actions=_suggest_actions(message), results=[])
    task = await orchestrator.create_task(message)
    execution = await orchestrator.execute(task.id, require_approval=True)
    result_lines = []
    actions = []
    for result in execution.get("results", []):
        result_lines.append(f"{result.get('agent')}: {result.get('message')}")
        if result.get("requires_approval"):
            actions.append("Review and approve the next step")
    summary_prompt = (
        "User command:\n"
        f"{message}\n\n"
        "Agent execution notes:\n"
        + "\n".join(result_lines)
        + "\n\nReply as the desktop assistant. Keep it conversational and hide backend details."
    )
    if _action_command(message):
        reply = _fallback_reply(message, execution.get("results", []))
    else:
        reply = await llm_service.complete(summary_prompt, SYSTEM_PROMPT)
    if not reply.strip() or "Ollama is not reachable" in reply:
        reply = _fallback_reply(message, execution.get("results", []))
    await memory_store.add("chat", f"Assistant: {reply}", {"conversation_id": conversation_id, "task_id": task.id})
    if not actions:
        actions = _suggest_actions(message)
    return ChatResponse(
        reply=reply,
        status=execution.get("status", "completed"),
        task_id=task.id,
        actions=actions,
        results=execution.get("results", []),
    )


def _suggest_actions(message: str) -> list[str]:
    lowered = message.lower()
    if "job" in lowered or "apply" in lowered:
        return ["Export job tracker", "Find latest resume", "Draft cover letter"]
    if "browser" in lowered or "search" in lowered:
        return ["Open browser session", "Summarize results"]
    if "remember" in lowered:
        return ["Show memory"]
    return ["Open Chrome", "Research a topic", "Find AI internships", "Export job tracker"]


def _action_command(message: str) -> bool:
    lowered = message.lower()
    return any(
        word in lowered
        for word in [
            "open chrome",
            "launch",
            "start ",
            "youtube",
            "search",
            "find my latest resume",
            "remember",
            "export",
        ]
    )


def _plain_chat(message: str) -> bool:
    lowered = message.lower().strip()
    command_words = [
        "open",
        "launch",
        "start",
        "search",
        "youtube",
        "apply",
        "job",
        "internship",
        "resume",
        "remember",
        "export",
        "schedule",
        "email",
        "file",
        "folder",
        "research",
        "summarize",
    ]
    return not any(lowered.startswith(word) or f" {word} " in f" {lowered} " for word in command_words)


def _fallback_reply(message: str, results: list[dict]) -> str:
    if results:
        lines = [f"{item.get('message', '')}" for item in results if item.get("message")]
        return "I handled that locally. " + " ".join(lines[:2])
    lowered = message.lower()
    if "remember" in lowered:
        return "I saved that to local memory."
    if "chrome" in lowered or "browser" in lowered or "search" in lowered:
        return "I opened the browser task locally and kept the window open."
    return "I understood that and queued the local workflow. Start Ollama for richer reasoning responses."
