"""
The 5 LangGraph tools available to the HCP Interaction Agent.

1. log_interaction        (required)
2. edit_interaction        (required)
3. fetch_hcp_history
4. schedule_followup
5. flag_compliance_issue
"""
import json
import datetime as dt
from langchain_core.tools import tool

from app.database import SessionLocal
from app.models import HCP, Interaction
from app.agent.llm import get_llm

EXTRACTION_PROMPT = """You are a CRM data-extraction assistant for pharmaceutical field reps.
From the rep's free-text note below, extract structured fields as strict JSON with these keys:
- topics_discussed (short comma-separated string of drug/product topics discussed)
- samples_given (comma-separated string of sample products + quantities, or "" if none)
- sentiment (one of: positive, neutral, negative — the HCP's reaction)
- channel (one of: visit, call, email, virtual — best guess, default "visit")
- follow_up_notes (short string, or "" if no follow-up mentioned)

Rep's note:
\"\"\"{note}\"\"\"

Return ONLY the JSON object, no markdown, no commentary.
"""

COMPLIANCE_PROMPT = """You are a pharmaceutical compliance reviewer. Regulated life-science reps
must not promote drugs for off-label use, make unsubstantiated efficacy/safety claims, or offer
improper inducements. Review the note below and respond with strict JSON:
{{"flag": true/false, "reason": "one sentence explanation, empty string if flag is false"}}

Note:
\"\"\"{note}\"\"\"

Return ONLY the JSON object.
"""


def _safe_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    try:
        return json.loads(text)
    except Exception:
        return {}


@tool
def log_interaction(hcp_id: str, raw_note: str, rep_name: str = "Field Rep") -> str:
    """Log a new HCP interaction from a rep's free-text note (e.g. from chat).
    Uses the LLM to extract topics discussed, samples given, sentiment, channel,
    and follow-up notes, then saves a new Interaction record.
    Args:
        hcp_id: the id of the HCP this interaction is with.
        raw_note: the rep's free-text description of what happened.
        rep_name: name of the rep logging the interaction.
    Returns a JSON string of the created interaction.
    """
    db = SessionLocal()
    try:
        hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
        if not hcp:
            return json.dumps({"error": f"No HCP found with id {hcp_id}"})

        llm = get_llm()
        extracted = _safe_json(llm.invoke(EXTRACTION_PROMPT.format(note=raw_note)).content)

        interaction = Interaction(
            hcp_id=hcp_id,
            rep_name=rep_name,
            channel=extracted.get("channel") or "visit",
            interaction_date=dt.datetime.utcnow(),
            topics_discussed=extracted.get("topics_discussed", ""),
            samples_given=extracted.get("samples_given", ""),
            sentiment=extracted.get("sentiment", "neutral"),
            notes=raw_note,
            follow_up_notes=extracted.get("follow_up_notes") or None,
            source="chat",
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)

        return json.dumps({
            "id": interaction.id,
            "hcp_name": hcp.name,
            "topics_discussed": interaction.topics_discussed,
            "samples_given": interaction.samples_given,
            "sentiment": interaction.sentiment,
            "channel": interaction.channel,
            "follow_up_notes": interaction.follow_up_notes,
        })
    finally:
        db.close()


@tool
def edit_interaction(interaction_id: str, field_updates: str) -> str:
    """Edit/modify a previously logged interaction.
    Args:
        interaction_id: id of the interaction to update.
        field_updates: a JSON string of fields to change, e.g.
            '{"sentiment": "positive", "notes": "corrected note"}'.
            Allowed fields: channel, topics_discussed, samples_given, sentiment,
            notes, follow_up_notes.
    Returns a JSON string of the updated interaction.
    """
    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"error": f"No interaction found with id {interaction_id}"})

        updates = _safe_json(field_updates) if isinstance(field_updates, str) else field_updates
        allowed = {"channel", "topics_discussed", "samples_given", "sentiment", "notes", "follow_up_notes"}
        for key, value in updates.items():
            if key in allowed:
                setattr(interaction, key, value)

        db.commit()
        db.refresh(interaction)
        return json.dumps({
            "id": interaction.id,
            "updated_fields": list(updates.keys()),
            "topics_discussed": interaction.topics_discussed,
            "sentiment": interaction.sentiment,
        })
    finally:
        db.close()


@tool
def fetch_hcp_history(hcp_id: str, limit: int = 5) -> str:
    """Fetch recent past interactions for an HCP, useful for giving the rep
    context before/while logging a new interaction (e.g. 'what did we discuss last time?').
    Args:
        hcp_id: id of the HCP.
        limit: max number of past interactions to return.
    Returns a JSON string list of past interactions.
    """
    db = SessionLocal()
    try:
        rows = (
            db.query(Interaction)
            .filter(Interaction.hcp_id == hcp_id)
            .order_by(Interaction.interaction_date.desc())
            .limit(limit)
            .all()
        )
        history = [
            {
                "date": r.interaction_date.isoformat(),
                "channel": r.channel,
                "topics_discussed": r.topics_discussed,
                "sentiment": r.sentiment,
                "follow_up_notes": r.follow_up_notes,
            }
            for r in rows
        ]
        return json.dumps(history)
    finally:
        db.close()


@tool
def schedule_followup(interaction_id: str, follow_up_date: str, follow_up_notes: str = "") -> str:
    """Schedule a follow-up action tied to a logged interaction.
    Args:
        interaction_id: id of the interaction to attach the follow-up to.
        follow_up_date: ISO date/time string for the follow-up (e.g. '2026-08-01').
        follow_up_notes: what should happen at the follow-up.
    Returns a JSON string confirming the scheduled follow-up.
    """
    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"error": f"No interaction found with id {interaction_id}"})

        try:
            parsed_date = dt.datetime.fromisoformat(follow_up_date)
        except ValueError:
            parsed_date = dt.datetime.utcnow() + dt.timedelta(days=7)

        interaction.follow_up_date = parsed_date
        interaction.follow_up_notes = follow_up_notes or interaction.follow_up_notes
        db.commit()
        return json.dumps({
            "id": interaction.id,
            "follow_up_date": interaction.follow_up_date.isoformat(),
            "follow_up_notes": interaction.follow_up_notes,
        })
    finally:
        db.close()


@tool
def flag_compliance_issue(interaction_id: str) -> str:
    """Review a logged interaction's notes for potential regulatory/compliance
    issues (e.g. off-label promotion, unsubstantiated claims) using the LLM,
    and set the compliance flag on the record if needed.
    Args:
        interaction_id: id of the interaction to review.
    Returns a JSON string with the flag result.
    """
    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"error": f"No interaction found with id {interaction_id}"})

        llm = get_llm()
        text_to_review = interaction.notes or interaction.topics_discussed or ""
        result = _safe_json(llm.invoke(COMPLIANCE_PROMPT.format(note=text_to_review)).content)

        interaction.compliance_flag = bool(result.get("flag", False))
        interaction.compliance_reason = result.get("reason") or None
        db.commit()

        return json.dumps({
            "id": interaction.id,
            "compliance_flag": interaction.compliance_flag,
            "compliance_reason": interaction.compliance_reason,
        })
    finally:
        db.close()


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    fetch_hcp_history,
    schedule_followup,
    flag_compliance_issue,
]
