
import csv
import re
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent

PRODUCTS_FILE = ROOT / "data" / "products.csv"
ORDERS_FILE = ROOT / "data" / "orders.csv"
FAQ_FILE = ROOT / "faqs.txt"


def list_products():
    """Read and normalize products from CSV."""

    if not PRODUCTS_FILE.exists():
        return []

    with PRODUCTS_FILE.open(
        "r", newline="", encoding="utf-8-sig"
    ) as f:
        products = list(csv.DictReader(f))

    for product in products:
        product["stock"] = int(product.get("stock", 0) or 0)
        product["price"] = float(product.get("price", 0) or 0)

        product["stock_status"] = (
            "In Stock" if product["stock"] > 0
            else "Out of Stock"
        )

        # Preserve the actual CSV description.
        product["description"] = (
            product.get("description", "") or ""
        )

    return products


def get_product_catalog():
    """Return the complete product catalog."""
    return list_products()


def find_product(text):
    """Find a product using its ID, name, brand or description."""

    query = text.lower().strip()
    products = list_products()

    if not query:
        return None

    # Exact product ID match
    for product in products:
        if product["product_id"].lower() in query:
            return product

    # Exact or partial product name match
    for product in products:
        name = product["name"].lower()

        if name in query:
            return product

    # Search by matching meaningful product-name words
    query_words = set(re.findall(r"[a-z0-9]+", query))

    best_product = None
    best_score = 0

    for product in products:
        name_words = set(
            re.findall(r"[a-z0-9]+", product["name"].lower())
        )

        if not name_words:
            continue

        matched = query_words.intersection(name_words)
        score = len(matched) / len(name_words)

        if score > best_score:
            best_score = score
            best_product = product

    if best_score >= 0.5:
        return best_product

    # Search brand and description if the name did not match.
    for product in products:
        searchable = (
            product["brand"] + " " +
            product["description"]
        ).lower()

        if any(
            word in searchable
            for word in query_words
            if len(word) > 2
        ):
            return product

    return None


def search_faq(question):
    """Read store FAQ and policies."""

    if not FAQ_FILE.exists():
        return "No FAQ information has been added yet."

    return FAQ_FILE.read_text(encoding="utf-8")[:5000]


def create_order_request(chat_id, product, quantity, unit_price):
    """Save an order request in CSV."""

    order_id = "REQ" + uuid.uuid4().hex[:8].upper()

    new_file = not ORDERS_FILE.exists()

    ORDERS_FILE.parent.mkdir(parents=True, exist_ok=True)

    with ORDERS_FILE.open(
        "a", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "order_id",
                "chat_id",
                "product",
                "quantity",
                "unit_price",
                "total",
                "status"
            ]
        )

        if new_file:
            writer.writeheader()

        writer.writerow({
            "order_id": order_id,
            "chat_id": chat_id,
            "product": product,
            "quantity": quantity,
            "unit_price": unit_price,
            "total": quantity * unit_price,
            "status": "Awaiting owner review"
        })

    return order_id


def find_order(text):
    """Find an order by its ID."""

    match = re.search(
        r"\b(?:ORD|REQ)[A-Z0-9-]+\b",
        text.upper()
    )

    if not match or not ORDERS_FILE.exists():
        return None

    order_id = match.group(0)

    with ORDERS_FILE.open(
        "r", newline="", encoding="utf-8"
    ) as f:
        for row in csv.DictReader(f):
            if row.get("order_id", "").upper() == order_id:
                return row

    return None
