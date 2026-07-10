import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from app.database import get_db
from app import models, schemas
from app.agent.graph import agent_graph

router = APIRouter(prefix="/api/chat", tags=["chat"])

# naive in-memory session store keyed by session_id (fine for a demo/assignment)
_SESSIONS: dict[str, list] = {}


@router.post("", response_model=schemas.ChatResponse)
def chat(payload: schemas.ChatMessage, db: Session = Depends(get_db)):
    history = _SESSIONS.setdefault(payload.session_id, [])

    context_prefix = ""
    if payload.hcp_id:
        hcp = db.query(models.HCP).filter(models.HCP.id == payload.hcp_id).first()
        if hcp:
            context_prefix = f"[Context: this conversation concerns HCP id={hcp.id}, name={hcp.name}] "

    history.append(HumanMessage(content=context_prefix + payload.message))

    result = agent_graph.invoke({"messages": history})
    messages = result["messages"]
    _SESSIONS[payload.session_id] = messages

    tool_calls_made = []
    created_or_updated_interaction_id = None

    for m in messages:
        if isinstance(m, AIMessage) and getattr(m, "tool_calls", None):
            for tc in m.tool_calls:
                tool_calls_made.append(tc["name"])
        if isinstance(m, ToolMessage):
            try:
                parsed = json.loads(m.content)
                if isinstance(parsed, dict) and parsed.get("id"):
                    created_or_updated_interaction_id = parsed["id"]
            except Exception:
                pass

    final_reply = messages[-1].content if messages else ""

    interaction_out = None
    if created_or_updated_interaction_id:
        row = db.query(models.Interaction).filter(
            models.Interaction.id == created_or_updated_interaction_id
        ).first()
        if row:
            interaction_out = schemas.InteractionOut.model_validate(row)

    return schemas.ChatResponse(
        reply=final_reply,
        tool_calls=tool_calls_made,
        interaction=interaction_out,
    )
