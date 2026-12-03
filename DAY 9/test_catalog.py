
from tools import list_products, get_product_catalog, find_product

products = list_products()

print("Total Products:", len(products))

print("\nFirst Product:")
print(products[0] if products else "No products found")

print("\nProduct Search:")
print(find_product("wireless mouse"))

print("\nCategory Count:")

categories = {}

for product in products:
    category = product["category"]
    categories[category] = categories.get(category, 0) + 1

for category, count in categories.items():
    print(category, ":", count)

print("\nCatalog Count:", len(get_product_catalog()))
