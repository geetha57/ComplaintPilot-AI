"""
Defines the LangGraph StateGraph that powers the AI Copilot.

Flow:

    START -> intent_node -> (route: new vs edit)
                                  |                 |
                             extract_node       edit_node
                                  |___________________|
                                          |
                                     risk_node
                                          |
                                         END

The intent node decides whether the incoming message is a brand-new
complaint or a correction to one already on screen, and routes to the
matching node. Both paths converge on the risk assessment node, since
severity/priority should be re-evaluated any time the complaint data
changes.
"""
from langgraph.graph import StateGraph, END

from app.langgraph.state import ComplaintState
from app.langgraph.nodes import intent_node, extract_node, edit_node, risk_node


def _route_after_intent(state: ComplaintState) -> str:
    return "edit_node" if state["mode"] == "edit" else "extract_node"


def build_complaint_graph():
    graph = StateGraph(ComplaintState)

    graph.add_node("intent_node", intent_node)
    graph.add_node("extract_node", extract_node)
    graph.add_node("edit_node", edit_node)
    graph.add_node("risk_node", risk_node)

    graph.set_entry_point("intent_node")

    graph.add_conditional_edges(
        "intent_node",
        _route_after_intent,
        {"extract_node": "extract_node", "edit_node": "edit_node"},
    )

    graph.add_edge("extract_node", "risk_node")
    graph.add_edge("edit_node", "risk_node")
    graph.add_edge("risk_node", END)

    return graph.compile()


# Compiled once at import time and reused across requests
complaint_graph = build_complaint_graph()
