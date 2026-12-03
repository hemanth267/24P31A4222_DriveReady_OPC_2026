
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from tools import (
    find_product,
    list_products,
    get_product_catalog,
    find_order,
    search_faq,
    create_order_request
)

load_dotenv()

_api_key = os.getenv("GROQ_API_KEY")

_llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    temperature=0.2,
    api_key=_api_key,
) if _api_key else None


def _ask_llm(instructions: str, question: str) -> str:

    if _llm is None:
        return (
            "The AI language model is not configured yet. "
            "Please contact the store owner."
        )

    prompt = (
        f"{instructions}\n\n"
        f"Customer message: {question}\n\n"
        "Reply clearly and briefly."
    )

    return _llm.invoke(prompt).content


def sales_agent(state):

    message = state.get("message", "")
    query = message.lower()

    catalog_keywords = [
        "products",
        "catalog",
        "what do you sell",
        "what are available",
        "available products",
        "what are the products",
        "show me products",
        "list products"
    ]

    # Display complete product catalog
    if any(word in query for word in catalog_keywords):

        catalog = get_product_catalog()

        if not catalog:
            return {
                "response": (
                    "Our product catalog is currently empty. "
                    "Please contact the store owner."
                )
            }

        lines = ["Here are our available products:\n"]

        current_category = None

        for product in catalog:

            category = product["category"]

            if category != current_category:
                lines.append(f"\n📂 {category}")
                current_category = category

            status = (
                "In Stock"
                if product["stock"] > 0
                else "Out of Stock"
            )

            lines.append(
                f"• {product['name']} - ₹{product['price']:g}\n"
                f"  Brand: {product['brand']}\n"
                f"  Availability: {status} "
                f"({product['stock']} units)"
            )

        return {"response": "\n".join(lines)}

    # Search for a specific product
    product = find_product(message)

    if product:

        return {
            "response": (
                f"Product: {product['name']}\n"
                f"Product ID: {product['product_id']}\n"
                f"Category: {product['category']}\n"
                f"Brand: {product['brand']}\n"
                f"Description: {product['description']}\n"
                f"Price: ₹{product['price']:g}\n"
                f"Stock: {product['stock']}\n"
                f"Availability: {product['stock_status']}"
            )
        }

    # Answer other questions using store information
    context = search_faq(message)

    answer = _ask_llm(
        "You are TechZone's e-commerce sales assistant. "
        "Never invent product information, prices, availability, "
        "contact details, discounts or store policies. "
        "Only use the provided store information. "
        "If information is unavailable, clearly say you don't know "
        "and ask the customer to contact the store owner.",
        f"{message}\nStore information: {context}"
    )

    return {"response": answer}


def support_agent(state):

    message = state.get("message", "")
    context = search_faq(message)

    answer = _ask_llm(
        "You are a polite e-commerce customer-support assistant. "
        "Explain return, refund, delivery and payment policies "
        "only when supported by the store information. "
        "Do not promise a refund or claim an action was completed.",
        f"{message}\nStore FAQ/policy information: {context}",
    )

    return {"response": answer}


def order_agent(state):

    message = state.get("message", "")

    order = find_order(message)

    if order:
        return {
            "response": (
                f"Order {order['order_id']}\n"
                f"Product: {order['product']}\n"
                f"Quantity: {order['quantity']}\n"
                f"Total: ₹{order['total']}\n"
                f"Status: {order['status']}"
            )
        }

    product = find_product(message)

    if product and product["stock"] > 0:

        request_id = create_order_request(
            chat_id=state.get("chat_id", ""),
            product=product["name"],
            quantity=1,
            unit_price=product["price"],
        )

        return {
            "response": (
                f"I found {product['name']} "
                f"at ₹{product['price']:g}.\n"
                f"I've saved an order request "
                f"({request_id}) for the store team to review.\n"
                "This is not a confirmed purchase or payment."
            )
        }

    return {
        "response": (
            "I can help check an order. Please send your order ID. "
            "To request a product, mention its exact name."
        )
    }


def marketing_agent(state):

    message = state.get("message", "")

    answer = _ask_llm(
        "You are an e-commerce marketing assistant. "
        "Create engaging but truthful promotional copy. "
        "Do not invent discounts, product features or claims.",
        message,
    )

    return {"response": answer}
