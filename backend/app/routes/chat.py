import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ..agent.loop import run_agent
from ..auth import get_current_user
from ..cache import rate_limit
from ..db import get_session
from ..models import AgentRun, User
from ..schemas import ChatIn

router = APIRouter(tags=["chat"])


@router.post("/chat")
async def chat(
    body: ChatIn,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> StreamingResponse:
    await rate_limit(user.id)

    async def event_stream():
        steps: list[dict] = []
        answer = ""
        async for event in run_agent(body.question, user.id, session):
            if event["type"] == "answer":
                answer = event["text"]
            else:
                steps.append(event)
            yield f"data: {json.dumps(event)}\n\n"
        session.add(AgentRun(user_id=user.id, question=body.question, answer=answer, steps=steps))
        await session.commit()
        yield "data: " + json.dumps({"type": "done"}) + "\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
