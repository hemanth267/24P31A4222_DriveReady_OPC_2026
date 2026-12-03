from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from agents import sales_agent, support_agent, order_agent, marketing_agent

class TeamState(TypedDict, total=False):
    message: str
    chat_id: str
    intent: str
    response: str

def supervisor(state: TeamState):
    text = state.get("message", "").lower()

    if any(word in text for word in ["order status", "track", "tracking", "ord"]):
        intent = "orders"
    elif any(word in text for word in ["return", "refund", "damaged", "complaint", "payment"]):
        intent = "support"
    elif any(word in text for word in ["instagram", "caption", "promotion", "advert", "marketing"]):
        intent = "marketing"
    else:
        intent = "sales"

    return {"intent": intent}

def route(state: TeamState):
    return state.get("intent", "sales")

builder = StateGraph(TeamState)
builder.add_node("supervisor", supervisor)
builder.add_node("sales", sales_agent)
builder.add_node("support", support_agent)
builder.add_node("orders", order_agent)
builder.add_node("marketing", marketing_agent)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges(
    "supervisor",
    route,
    {
        "sales": "sales",
        "support": "support",
        "orders": "orders",
        "marketing": "marketing",
    },
)
for node in ["sales", "support", "orders", "marketing"]:
    builder.add_edge(node, END)

graph = builder.compile()
