from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from tools import llm, ITEM_NAMES, find_variant, save_order, reduce_stock


class Order(BaseModel):
    """A clothing order taken from a customer's message."""
    name: str = Field(description="Customer's first name")
    item: Literal[tuple(ITEM_NAMES)] = Field(description="Product from the catalogue")
    size: Literal["S", "M", "L", "XL"] = Field(description="Clothing size")
    color: str = Field(description="Colour as the customer said it, e.g. black")
    qty: int = Field(description="How many pieces", ge=1)
    city: str = Field(description="City the order should be delivered to")


class StoreState(TypedDict, total=False):
    message: str
    order: dict
    problem: str
    approved: bool
    reply: str


extractor = llm.with_structured_output(Order)


def sales(state: StoreState) -> dict:                   # Sales agent: read the message, price it, check stock
    o = extractor.invoke(state["message"]).model_dump()
    variant = find_variant(o["item"], o["size"], o["color"])

    if variant is None:
        return {"order": o, "problem":
                f"Sorry {o['name']}, we don't carry {o['item']} in {o['color']}, size {o['size']}."}
    if variant["stock"] == 0:
        return {"order": o, "problem":
                f"Sorry {o['name']}, the {o['color']} {o['item']} in size {o['size']} is out of stock."}
    if o["qty"] > variant["stock"]:
        return {"order": o, "problem":
                f"Sorry {o['name']}, we have only {variant['stock']} of the {o['color']} {o['item']} "
                f"in size {o['size']} left."}

    return {"order": {**o, "color": variant["color"],            # use the catalogue spelling
                      "product_id": variant["product_id"], "total": variant["price"] * o["qty"]}}


def after_sales(state: StoreState) -> str:
    return "unavailable" if state.get("problem") else "owner_approval"


def unavailable(state: StoreState) -> dict:             # nothing to approve, tell the customer why
    return {"reply": state["problem"]}


def owner_approval(state: StoreState) -> dict:          # pause here and ask the store owner
    decision = interrupt({"question": "Approve this order?", "order": state["order"]})
    return {"approved": str(decision).strip().lower() in ("yes", "y")}


def after_approval(state: StoreState) -> str:
    return "operations" if state["approved"] else "decline"


def operations(state: StoreState) -> dict:              # Operations agent: runs only after a yes
    o = state["order"]
    order_id = save_order(o)
    reduce_stock(o["product_id"], o["qty"])
    return {"reply": f"Order {order_id} confirmed, {o['name']}! {o['qty']} x {o['color']} {o['item']} "
                     f"(size {o['size']}) to {o['city']}. Total Rs {o['total']}."}


def decline(state: StoreState) -> dict:
    return {"reply": "Sorry, we can't confirm this order right now. The store owner will contact you shortly."}


builder = StateGraph(StoreState)
builder.add_node("sales", sales)
builder.add_node("unavailable", unavailable)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "sales")
builder.add_conditional_edges("sales", after_sales,
                              {"unavailable": "unavailable", "owner_approval": "owner_approval"})
builder.add_conditional_edges("owner_approval", after_approval,
                              {"operations": "operations", "decline": "decline"})
builder.add_edge("unavailable", END)
builder.add_edge("operations", END)
builder.add_edge("decline", END)

graph = builder.compile(checkpointer=InMemorySaver())
