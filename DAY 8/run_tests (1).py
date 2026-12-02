"""Runs every row of tests/tests.csv through the team.
Works on a temporary COPY of the data folder, so your real orders.csv and stock never change."""
import csv, os, shutil, sys, tempfile, uuid

ROOT = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
shutil.copytree(os.path.join(ROOT, "data"), os.path.join(tmp, "data"),
                ignore=shutil.ignore_patterns("chroma"))
sys.path.insert(0, ROOT)
os.chdir(tmp)                                    # tools.py uses relative paths like data/orders.csv

from langgraph.types import Command
from team import graph

with open(os.path.join(ROOT, "tests", "tests.csv"), newline="") as f:
    rows = list(csv.DictReader(f))

passed = 0
for r in rows:
    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": 15}
    result = graph.invoke({"message": r["message"], "done": []}, config)
    asked = "__interrupt__" in result
    if asked and r["owner_answer"]:
        result = graph.invoke(Command(resume=r["owner_answer"]), config)
    reply = result.get("reply", "")
    ok = (asked == (r["expect_approval"] == "yes")) and r["must_include"].lower() in reply.lower()
    passed += ok
    print("PASS" if ok else "FAIL", "|", r["message"][:50], "| approval asked:", asked, "| reply:", reply[:70].replace("\n", " "))
print(f"\n{passed}/{len(rows)} passed (real data untouched)")
