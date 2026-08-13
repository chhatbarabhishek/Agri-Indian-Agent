"""
AI Chatbot / Assistant API router.
Powered by IBM Granite via the Orchestrator Agent.
"""
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.agents.orchestrator import OrchestratorAgent
from app.api.deps import CurrentUser, DBSession
from app.models.models import ChatMessage, ChatSession
from app.schemas.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/chatbot", tags=["chatbot"])


@router.post("/message", response_model=ChatResponse)
async def send_message(req: ChatRequest, current_user: CurrentUser, db: DBSession):
    """
    Send a natural-language message to the AI assistant.
    The Orchestrator routes it to the appropriate specialist agent.
    """
    # Create or retrieve chat session
    session_id = req.session_id
    if session_id is None:
        session = ChatSession(user_id=current_user.id, lang=req.lang)
        db.add(session)
        await db.flush()
        session_id = session.id
    else:
        session_id = req.session_id

    # Save user message
    user_msg = ChatMessage(
        session_id=session_id,
        role="user",
        content=req.message,
    )
    db.add(user_msg)
    await db.flush()

    # Run orchestrator
    orchestrator = OrchestratorAgent()
    result = await orchestrator.process(
        message=req.message,
        farmer_id=str(current_user.id),
        db=db,
        lang=req.lang,
    )

    response_text = result.get("natural_response", "I'm processing your request.")

    # Save assistant message
    assistant_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=response_text,
        tool_calls={"agents_used": result.get("agents_used", [])},
    )
    db.add(assistant_msg)
    await db.commit()

    return ChatResponse(
        session_id=session_id,
        message_id=assistant_msg.id,
        response=response_text,
        agent_used=", ".join(result.get("agents_used", [])),
        data={k: v for k, v in result.items() if k not in ("natural_response", "agents_used")},
        is_demo=result.get("is_demo", True),
    )


@router.get("/history")
async def get_chat_history(
    current_user: CurrentUser,
    db: DBSession,
    limit: int = 50,
):
    """Return recent chat messages for the current user."""
    from sqlalchemy import select, desc
    sessions_q = await db.execute(
        select(ChatSession)
        .where(ChatSession.user_id == current_user.id)
        .order_by(desc(ChatSession.created_at))
        .limit(5)
    )
    sessions = sessions_q.scalars().all()
    if not sessions:
        return {"sessions": [], "messages": []}

    latest_session = sessions[0]
    msgs_q = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == latest_session.id)
        .order_by(ChatMessage.created_at)
        .limit(limit)
    )
    messages = msgs_q.scalars().all()

    return {
        "session_id": str(latest_session.id),
        "messages": [
            {"role": m.role, "content": m.content, "created_at": m.created_at.isoformat()}
            for m in messages
        ],
    }
