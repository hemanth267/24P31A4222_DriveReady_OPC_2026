import csv
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()                                   # reads GROQ_API_KEY from .env
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_retries=3)

PRODUCTS_FILE = "data/products.csv"
ORDERS_FILE = "data/orders.csv"
ORDER_FIELDS = ["order_id", "name", "item", "size", "color", "qty", "city", "total"]


def load_products(path: str = PRODUCTS_FILE) -> list[dict]:
    """Read the catalogue. Every row is one variant (item + colour + size)."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["price"] = int(r["price"])
        r["stock"] = int(r["stock"])
    return rows


# Product names are read from the CSV, so adding a product never needs a code change.
ITEM_NAMES = sorted({r["name"] for r in load_products()})


def find_variant(item: str, size: str, color: str, path: str = PRODUCTS_FILE) -> dict | None:
    """Return the catalogue row for this exact item/size/colour, or None if we don't sell it."""
    for r in load_products(path):
        if (r["name"].lower() == item.lower()
                and r["size"].upper() == size.upper()
                and r["color"].lower() == color.strip().lower()):
            return r
    return None


def next_order_id(path: str = ORDERS_FILE) -> str:
    """ORD101, ORD102, ... based on how many orders are already saved."""
    if not os.path.exists(path):
        return "ORD101"
    with open(path, newline="") as f:
        count = sum(1 for _ in csv.DictReader(f))
    return f"ORD{101 + count}"


def reduce_stock(product_id: str, qty: int, path: str = PRODUCTS_FILE) -> None:
    """Subtract the ordered quantity from that variant's stock."""
    rows = load_products(path)
    for r in rows:
        if r["product_id"] == product_id:
            r["stock"] = max(0, r["stock"] - qty)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["product_id", "name", "color", "size", "price", "stock"])
        writer.writeheader()
        writer.writerows(rows)


def save_order(order: dict, path: str = ORDERS_FILE) -> str:
    """Append one approved order to the orders file and return its order id."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    is_new = not os.path.exists(path)
    order_id = next_order_id(path)
    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=ORDER_FIELDS, extrasaction="ignore")
        if is_new:
            writer.writeheader()
        writer.writerow({**order, "order_id": order_id})
    return order_id
