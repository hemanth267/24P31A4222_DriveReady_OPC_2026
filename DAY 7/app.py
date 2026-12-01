import uuid
from langgraph.types import Command
from graph import graph

print("EcomAgent AI - Clothing Store Order Bot")
while True:
    msg = input("\nCustomer (or 'quit'): ").strip()
    if msg.lower() == "quit":
        break
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}   # one thread per order
    try:
        result = graph.invoke({"message": msg}, config)
        if "__interrupt__" in result:                              # graph is waiting for the owner
            o = result["__interrupt__"][0].value["order"]
            print(f"\nOWNER, approve? {o['name']} | {o['qty']} x {o['color']} {o['item']} "
                  f"(size {o['size']}) | deliver to {o['city']} | Rs {o['total']}")
            answer = input("yes / no: ")
            result = graph.invoke(Command(resume=answer), config)
        print("Bot:", result["reply"])
    except Exception as e:
        print("Bot: Sorry, I couldn't read that order. Please send your name, product, colour, size, quantity and city.")
        print("   (error:", e, ")")
