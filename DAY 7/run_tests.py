"""Runs every row in tests/test.csv through the graph and checks the answer.
Nothing is saved: each order stops at the owner-approval step and is never approved."""
import csv
import uuid
from graph import graph

with open("tests/test.csv", newline="") as f:
    rows = list(csv.DictReader(f))

passed = 0
for r in rows:
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    result = graph.invoke({"message": r["message"]}, config)
    if "__interrupt__" in result:
        text = str(result["__interrupt__"][0].value["order"])
    else:
        text = result["reply"]
    ok = r["must_include"].lower() in text.lower()
    passed += ok
    print(("PASS" if ok else "FAIL"), "|", r["message"][:55], "->", r["must_include"])
print(f"\n{passed}/{len(rows)} passed")
