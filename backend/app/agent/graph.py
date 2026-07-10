"""
The LangGraph agent that powers the HCP interaction chat.

Role of the agent:
The agent sits between the field rep's free-text/conversational input and the
CRM's structured data model. It decides, turn by turn, whether the rep is
trying to log a new interaction, edit an existing one, ask about HCP history,
schedule a follow-up, or flag/check a compliance concern - and calls the
appropriate tool. This lets a rep just "talk" about their day instead of
filling structured forms field-by-field, while the CRM still ends up with
clean, structured, auditable records (important for a regulated industry).

Graph shape: a standard ReAct loop -
    START -> agent (LLM decides) -> [tools?] -> agent -> ... -> END
"""
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage

from app.agent.llm import get_llm
from app.agent.tools import ALL_TOOLS

SYSTEM_PROMPT = """You are the HCP Interaction Agent inside an AI-first CRM used by
pharmaceutical field reps. You help reps log, edit, and manage their interactions
with Healthcare Professionals (HCPs) via natural conversation.

Guidelines:
- If the rep describes something that happened with an HCP (a visit, call, email),
  use the log_interaction tool to save it, once you know which hcp_id it's for.
- If the rep wants to correct or update a previous entry, use edit_interaction.
- If the rep asks about past visits/history with an HCP, use fetch_hcp_history.
- If the rep wants to set a reminder or next-visit plan, use schedule_followup.
- After logging any interaction with clinical claims, consider using
  flag_compliance_issue to check for regulatory concerns.
- Always confirm back to the rep in plain language what you logged/changed.
- If you don't have an hcp_id, ask the rep which HCP this concerns (or use the
  one provided in context).
"""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


def build_agent_graph():
    llm = get_llm().bind_tools(ALL_TOOLS)

    def call_model(state: AgentState):
        messages = state["messages"]
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
        response = llm.invoke(messages)
        return {"messages": [response]}

    def should_continue(state: AgentState):
        last = state["messages"][-1]
        if getattr(last, "tool_calls", None):
            return "tools"
        return END

    graph = StateGraph(AgentState)
    graph.add_node("agent", call_model)
    graph.add_node("tools", ToolNode(ALL_TOOLS))

    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()


# Singleton compiled graph
agent_graph = build_agent_graph()
