"""Tools the agent can call. Each tool is scoped to the current user's data."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Chunk, Document

TOOLS = [
    {
        "name": "search_docs",
        "description": "Search the user's uploaded documents and return the most relevant passages.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "What to look for"}},
            "required": ["query"],
        },
    },
]


async def search_docs(query: str, user_id: int, session: AsyncSession) -> str:
    # TODO (day 2): embed `query` and order by pgvector cosine distance:
    #   Chunk.embedding.cosine_distance(query_embedding)
    # For now: simple keyword match so the loop is testable end to end.
    stmt = (
        select(Chunk.content, Document.filename)
        .join(Document, Chunk.document_id == Document.id)
        .where(Document.user_id == user_id, Chunk.content.ilike(f"%{query}%"))
        .limit(5)
    )
    rows = (await session.execute(stmt)).all()
    if not rows:
        return "No matching passages found."
    return "\n\n".join(f"[{filename}] {content}" for content, filename in rows)


async def execute_tool(name: str, args: dict, user_id: int, session: AsyncSession) -> str:
    if name == "search_docs":
        return await search_docs(args["query"], user_id, session)
    return f"Unknown tool: {name}"
