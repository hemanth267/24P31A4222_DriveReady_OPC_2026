import csv, os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
import chromadb
from langchain.tools import tool

load_dotenv()                                   # reads GROQ_API_KEY from .env
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_retries=3)

STORE_NAME = "StyleNest Clothing Store"          # demo store: change to your client's name
PRODUCTS_FILE = "data/products.csv"
ORDERS_FILE = "data/orders.csv"
ORDER_FIELDS = ["order_id", "name", "item", "size", "color", "qty", "city", "total"]
PRODUCT_FIELDS = ["product_id", "name", "color", "size", "price", "stock"]


# ---------- catalogue and orders (CSV) ----------
def load_products(path: str = PRODUCTS_FILE) -> list[dict]:
    """Read the catalogue. Every row is one variant (item + colour + size)."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["price"] = int(r["price"])
        r["stock"] = int(r["stock"])
    return rows


ITEM_NAMES = sorted({r["name"] for r in load_products()})


def find_variant(item: str, size: str, color: str, path: str = PRODUCTS_FILE) -> dict | None:
    """Return the catalogue row for this exact item/size/colour, or None if we don't sell it."""
    for r in load_products(path):
        if (r["name"].lower() == item.strip().lower()
                and r["size"].upper() == size.strip().upper()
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
        writer = csv.DictWriter(f, fieldnames=PRODUCT_FIELDS)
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


# ---------- store knowledge ----------
HOURS = {"monday": "10 am to 8 pm", "tuesday": "10 am to 8 pm", "wednesday": "10 am to 8 pm",
         "thursday": "10 am to 8 pm", "friday": "10 am to 8 pm", "saturday": "10 am to 9 pm",
         "sunday": "11 am to 6 pm"}

# Demo policies: replace these with your client's real rules before a real pilot.
FAQS = {
    "delivery":     "We deliver across India. Delivery is Rs 60, free for orders above Rs 999.",
    "delivery_time": "Delivery takes 3 to 5 working days after the order is confirmed.",
    "payment":      "We accept UPI, debit/credit cards and cash on delivery. COD adds Rs 40.",
    "returns":      "Unused items with tags can be returned within 7 days of delivery.",
    "exchange":     "Size exchanges are free once per order, within 7 days of delivery.",
    "refund":       "Refunds go back to the original payment method within 5 to 7 working days after we receive the return.",
    "cancellation": "Orders can be cancelled free of charge before they are shipped.",
    "damaged":      "If an item arrives damaged, send a photo within 48 hours and we will replace it.",
    "size_help":    "Sizes run S, M, L and XL. If you are between sizes, we suggest the larger one.",
    "care":         "Machine wash cold with similar colours. Do not bleach. Hoodies and jeans should be dried in shade.",
    "gift_wrap":    "Gift wrapping is Rs 30 per order, with a free message card.",
    "discounts":    "Bulk-order discounts need the owner's approval.",
}

client = chromadb.PersistentClient(path="data/chroma")        # saved on disk
faq = client.get_or_create_collection(name="stylenest_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))


# ---------- tools the Sales & Support agent can call ----------
@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the total price in rupees for a quantity of one product.

    Args:
        item: Product name, e.g. "Cotton T-Shirt", "Hoodie", "Denim Jeans" or "Kurta"
        qty: How many the customer wants
    """
    prices = {r["name"].lower(): r["price"] for r in load_products()}
    price = prices.get(item.lower().strip())
    if price is None:
        return f"'{item}' is not in our catalogue. We have: {', '.join(ITEM_NAMES)}."
    return f"{qty} x {item} = Rs {price * qty}"


@tool
def check_stock(item: str, size: str, color: str) -> str:
    """Check whether a product is available in a given size and colour.

    Args:
        item: Product name, e.g. "Hoodie"
        size: S, M, L or XL
        color: Colour, e.g. "Black"
    """
    v = find_variant(item, size, color)
    if v is None:
        return f"We don't carry {item} in {color}, size {size}."
    if v["stock"] == 0:
        return f"The {color} {item} in size {size} is out of stock."
    return f"{color} {item}, size {size}: in stock ({v['stock']} available), Rs {v['price']} each."


@tool
def store_hours(day: str) -> str:
    """Check the store's customer-support hours for a day of the week, e.g. "sunday"."""
    hours = HOURS.get(day.lower().strip())
    return f"Open {hours} on {day}." if hours else f"'{day}' is not a day of the week."


@tool
def search_faq(question: str) -> str:
    """Search the store's policies and FAQs: delivery, payment, returns, exchange, refunds,
    cancellation, damaged items, size help, care and gift wrap.
    Use for any question about rules or policies, not for prices, stock or opening hours."""
    results = faq.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])
