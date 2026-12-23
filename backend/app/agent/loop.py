"""Tool-calling agent loop with a hard step limit and per-step tracing."""

import time
from collections.abc import AsyncIterator

from anthropic import AsyncAnthropic
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from .tools import TOOLS, execute_tool

SYSTEM_PROMPT = (
    "You are a research assistant. Use the search_docs tool to find evidence in the "
    "user's documents before answering. Cite the filename for each claim. "
    "If the documents do not contain the answer, say so."
)


async def run_agent(question: str, user_id: int, session: AsyncSession) -> AsyncIterator[dict]:
    """Yield events: tool_call, tool_result, answer, error."""
    if not settings.anthropic_api_key:
        yield {"type": "error", "text": "ANTHROPIC_API_KEY is not set"}
        return

    client = AsyncAnthropic(api_key=settings.anthropic_api_key)
    messages: list[dict] = [{"role": "user", "content": question}]

    for _ in range(settings.agent_max_steps):
        response = await client.messages.create(
            model=settings.anthropic_model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            text = "".join(b.text for b in response.content if b.type == "text")
            yield {"type": "answer", "text": text}
            return

        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            yield {"type": "tool_call", "name": block.name, "input": block.input}
            started = time.perf_counter()
            output = await execute_tool(block.name, block.input, user_id, session)
            latency_ms = round((time.perf_counter() - started) * 1000)
            yield {"type": "tool_result", "name": block.name, "output": output[:500], "latency_ms": latency_ms}
            tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
        messages.append({"role": "user", "content": tool_results})

    yield {"type": "error", "text": f"Stopped after {settings.agent_max_steps} steps without a final answer"}
