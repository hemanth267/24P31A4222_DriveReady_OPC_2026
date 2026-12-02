import logging
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt
from tools import (llm, STORE_NAME, ITEM_NAMES, find_variant, save_order, reduce_stock,
                   get_price, check_stock, store_hours, search_faq)

log = logging.getLogger("team")


class Order(BaseModel):
    name: str = Field(description="Customer's first name")
    item: Literal[tuple(ITEM_NAMES)] = Field(description="Product from the catalogue")
    size: Literal["S", "M", "L", "XL"] = Field(description="Clothing size")
    color: str = Field(description="Colour as the customer said it, e.g. black")
    qty: int = Field(description="How many pieces", ge=1)
    city: str = Field(description="City the order should be delivered to")


class OrderCheck(BaseModel):
    complete: bool = Field(description="True only if name, product, size, colour, quantity and city are ALL given")
    order: Optional[Order] = Field(default=None, description="Fill only when complete is true")


SALES_PROMPT = f"""You are Sales & Support for {STORE_NAME}.
Use get_price, check_stock, store_hours and search_faq; never guess prices, stock or policies.
If the customer wants to order, make sure you have their name, product, size, colour, quantity
and delivery city; ask for anything missing. Never promise a delivery date beyond what search_faq says.
When an order is complete, tell them the total and that the owner will confirm it. Under 60 words."""

sales_agent = create_agent(model=llm,
                           tools=[get_price, check_stock, store_hours, search_faq],
                           system_prompt=SALES_PROMPT)
checker = llm.with_structured_output(OrderCheck)


def availability(o: dict) -> tuple[Optional[dict], Optional[str]]:
    """Check an order against the catalogue. Returns (variant, None) or (None, problem message)."""
    v = find_variant(o["item"], o["size"], o["color"])
    if v is None:
        return None, f"Sorry {o['name']}, we don't carry {o['item']} in {o['color']}, size {o['size']}."
    if v["stock"] == 0:
        return None, f"Sorry {o['name']}, the {v['color']} {o['item']} in size {o['size']} is out of stock."
    if o["qty"] > v["stock"]:
        return None, (f"Sorry {o['name']}, we have only {v['stock']} of the {v['color']} {o['item']} "
                      f"in size {o['size']} left.")
    return v, None


def sales(state: dict) -> dict:                      # writes: reply, order (ONLY this agent), done
    result = sales_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    update = {"reply": result["messages"][-1].content, "done": state.get("done", []) + ["sales"]}
    check = checker.invoke(state["message"])
    if check.complete and check.order:
        o = check.order.model_dump()
        variant, problem = availability(o)
        if problem:                                  # never pass an order we can't fulfil to the owner
            update["reply"] = problem
        else:
            o.update(color=variant["color"], product_id=variant["product_id"],
                     total=variant["price"] * o["qty"])
            update["order"] = o
    log.info("sales: order=%s", update.get("order"))
    return update


def marketing(state: dict) -> dict:                  # writes: post, reply, done. Drafts only, posts nothing
    post = llm.invoke([
        ("system", f"You write short, warm Instagram posts for {STORE_NAME}. "
                   "Under 40 words. Never invent prices, discounts or offers the owner didn't give."),
        ("human", state["message"])]).content
    log.info("marketing: draft post written")
    return {"post": post, "reply": "Draft post for you to review:\n" + post,
            "done": state.get("done", []) + ["marketing"]}


def owner_approval(state: dict) -> dict:             # writes: approved. Pauses until the owner answers
    decision = interrupt({"question": "Approve this order?", "order": state["order"]})
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("owner_approval: approved=%s", approved)
    return {"approved": approved}


def operations(state: dict) -> dict:                 # writes: invoice, reply, done. Runs only after a yes
    o = state["order"]
    order_id = save_order(o)
    reduce_stock(o["product_id"], o["qty"])
    invoice = (f"INVOICE {order_id} · {STORE_NAME}\n"
               f"{o['name']} · {o['qty']} x {o['color']} {o['item']} (size {o['size']}) · deliver to {o['city']}\n"
               f"Total: Rs {o['total']}")
    log.info("operations: saved %s and invoiced Rs %s", order_id, o["total"])
    return {"invoice": invoice, "reply": f"Confirmed, {o['name']}!\n{invoice}",
            "done": state.get("done", []) + ["operations"]}


def decline(state: dict) -> dict:
    log.info("decline: owner said no")
    return {"reply": "Sorry, we can't confirm this order right now. The owner will contact you shortly."}
