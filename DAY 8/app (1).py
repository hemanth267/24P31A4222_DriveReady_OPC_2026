import logging, uuid
from langgraph.types import Command
from langgraph.errors import GraphRecursionError

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()])
from team import graph

print("EcomAgent AI - type a customer message, or start with 'Owner:' for owner requests. 'quit' to stop.")
while True:
    msg = input("\n> ").strip()
    if msg.lower() == "quit":
        break
    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": 15}
    try:
        result = graph.invoke({"message": msg, "done": []}, config)
        if "__interrupt__" in result:
            o = result["__interrupt__"][0].value["order"]
            print(f"OWNER, approve? {o['name']} · {o['qty']} x {o['color']} {o['item']} (size {o['size']}) "
                  f"· {o['city']} · Rs {o['total']}")
            result = graph.invoke(Command(resume=input("yes / no: ")), config)
        print("Bot:", result.get("reply", "Sorry, I couldn't help with that. The owner will reply personally."))
    except GraphRecursionError:
        print("Bot: Sorry, that took longer than expected. The owner will reply personally.")
    except Exception:
        logging.getLogger("team").exception("error")
        print("Bot: Sorry, something went wrong. Please try again.")
