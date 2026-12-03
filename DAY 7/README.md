# VS Code, hand-offs and owner approval

*Ai Agents Workshop · Level 3 Multi-agent · Day 7 (session 2 of 3) · Offline lab*

Week 2 starts in the lab. First, the project moves out of Colab into **VS Code**, as a real folder with its own settings and secrets. Then we split the Sweet Crumbs work into two parts, **Sales & Support** and **Operations**, and put the **owner's approval** between them: the graph stops, waits for the owner to say yes or no, and then carries on.

**2 hours** · 1 session · Trainer **50%** · Students **50%** · Runs in **VS Code** · Case study: **Sweet Crumbs Home Bakery**

---

## Today at a glance

Topics 1–2 set up the VS Code project everyone will use until Demo Day. Topics 3–8 build the first real two-part system with a human approval step.

1. **From Colab to VS Code** — Why a real project now · 10 min
2. **Project, venv and secrets** — Folder, .venv, .env, .gitignore · 20 min
3. **When to split an agent** — Five warning signs · 10 min
4. **Hand-off through the state** — What passes between agents · 10 min
5. **Checkpoints** — Save, pause, resume · 10 min
6. **Human in the loop** — What the owner must approve · 10 min
7. **interrupt() and resume** — Stop, ask, continue · 15 min
8. **The approval graph** — Sales → owner → Operations · 15 min

> **Where we are in the case study**
> On Day 6 the router sent orders straight to an agent that saved them. The owner wants control: **"Nothing is saved or confirmed until I say yes."** Today that rule becomes part of the graph. Tomorrow (Day 8) we add a Marketing agent and a supervisor to manage all three.

## 01. From Colab to VS Code

**Colab is great for learning one cell at a time. A product needs a real project: files you can organise, run from the terminal and leave running.**

|  | Google Colab (Week 1) | VS Code (Week 2) |
|---|---|---|
| Code lives in | One notebook of cells | A folder of `.py` files |
| Run with | Shift + Enter, cell by cell | `python app.py` in the terminal |
| API keys | Colab Secrets | A `.env` file, never uploaded |
| Libraries | `!pip install` each session | A virtual environment + `requirements.txt` |
| Keeps running? | Stops when the tab closes or sits idle | Runs as long as the program runs (needed for the Telegram bot on Day 9) |
| Saved data | Lost when the runtime resets | Files on disk: `data/orders.csv`, the Chroma folder |

> **Real world**
> Data scientists often explore in notebooks and then move the working code into a proper project before it goes live. Teams review, test and deploy projects, not notebooks.

> **Analogy**
> Colab is a **practice kitchen** in a cooking class: everything is set up for you, but you can't open a restaurant there. VS Code is **your own shop kitchen**: you arrange it, and it stays open.

> **Remember**
> - Same Python, same LangChain, new home: a folder, a terminal, a `.env` file.
> - Programs that must keep running (bots) need a real project.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. In VS Code, where does your Groq API key go?**

- A. Directly in `app.py`
- B. In `requirements.txt`
- C. In a `.env` file, read with `load_dotenv()` ✅
- D. In the README

*Why:* `.env` replaces Colab Secrets. The code reads it; Git never uploads it.

**2. Why can't the Sweet Crumbs Telegram bot simply live in Colab?**

- A. Colab sessions stop when idle or closed; a bot must keep running ✅
- B. Colab can't run Python
- C. Telegram blocks Google
- D. LangGraph doesn't work in Colab

*Why:* A bot has to listen for messages all the time. A notebook session isn't built for that.

</details>

## 02. Project, virtual environment and secrets

**One folder for the project, one virtual environment for its libraries, one `.env` for its secrets, and a `.gitignore` so secrets never reach GitHub.**

```text
my-ai-workforce/
├── app.py              # run this: python app.py
├── graph.py            # state, nodes, edges (LangGraph)
├── tools.py            # llm, MENU, tools, saving orders
├── requirements.txt    # the libraries this project needs
├── .env                # GROQ_API_KEY=...   (secret, never uploaded)
├── .gitignore          # tells Git what NOT to upload
├── data/               # orders.csv, the Chroma folder
└── tests/tests.csv     # your tests from Day 3
```

```bash
# In the VS Code terminal (View → Terminal), inside my-ai-workforce/
python -m venv .venv                      # 1. create the virtual environment (once)
.venv\Scripts\activate                    # 2a. Windows: switch it on
source .venv/bin/activate                 # 2b. Mac / Linux: switch it on
pip install -r requirements.txt           # 3. install the libraries into it
python app.py                             # 4. run
```

```text
# requirements.txt
langchain
langchain-groq
langgraph
chromadb
python-dotenv
pydantic
```

```text
# .gitignore
.env
.venv/
__pycache__/
data/chroma/
credentials.json
```

A **virtual environment** (`.venv`) is a private set of libraries for this project only, so different projects can't break each other. When it's switched on, the terminal shows `(.venv)` at the start of the line.

> **Real world**
> Automated bots scan public GitHub repositories for API keys around the clock. Developers who commit a `.env` by mistake can find their key misused within minutes. A `.gitignore` written **before** the first commit prevents it.

> **Analogy**
> The `.venv` is **each student's own pencil box**: nobody borrows your eraser and breaks your work. The `.env` is the **locker key**: kept in your pocket, never pinned on the notice board (GitHub).

> **Remember**
> - `python -m venv .venv` → activate → `pip install -r requirements.txt` → `python app.py`.
> - Write `.gitignore` first. `.env` and `credentials.json` must never be committed.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. What is a virtual environment for?**

- A. Running Python in the cloud
- B. Hiding the API key
- C. Making the model faster
- D. Giving this project its own private set of libraries ✅

*Why:* Each project gets its own versions of its libraries, so installing for one project can't break another.

**2. Which file stops `.env` from being uploaded to GitHub?**

- A. `requirements.txt`
- B. `.gitignore` ✅
- C. `app.py`
- D. `README.md`

*Why:* Git skips every file or folder listed in `.gitignore`.

</details>

## 03. When to split one agent into two

**Split when one agent is doing jobs that need different tools, different rules or a human in between.**

| Warning sign | Sweet Crumbs example |
|---|---|
| **Too many tools**: it keeps picking the wrong one | One agent with price, hours, FAQ, save, invoice, email and posting tools |
| **Rules that pull against each other** | "Be warm and chatty with customers" vs "be strict and exact with records" |
| **Different permissions** | Talking to customers is fine; writing to the Orders file needs care |
| **A human must check in between** | The owner approves before anything is saved |
| **Hard to test**: one change breaks something unrelated | Improving FAQ answers suddenly changes how orders are saved |

Today's split: **Sales & Support** talks to the customer and prepares a draft order. **Operations** saves confirmed orders. The **owner** sits between them.

> **Real world**
> In a jewellery shop, the salesperson who shows you designs doesn't also enter the bill and open the safe. Separate roles mean each person does one thing well, and no single person can make a costly mistake alone.

> **Analogy**
> A one-person shop where the same person takes orders, bakes, bills and delivers works for 5 customers a day. At 50 a day, things get missed. That's when you **hire a second person with a clear role**.

> **Remember**
> - Split for: too many tools, clashing rules, different permissions, a human in between, hard testing.
> - Don't split just to have more agents. Every hand-off adds cost and a place to go wrong.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. Which is a good reason to split the Sweet Crumbs agent?**

- A. Two agents sound more impressive in the demo
- B. The model is too slow
- C. The owner must approve orders before they're saved, so there's a human step in between ✅
- D. The system prompt has 5 lines

*Why:* A required human check between talking and saving is a natural boundary between two roles.

**2. What is the cost of splitting into more agents?**

- A. More model calls and more hand-offs where information can be lost ✅
- B. Nothing
- C. Agents can't use tools
- D. You can't use LangGraph

*Why:* Each agent and hand-off costs tokens and adds a place to go wrong. Split only when it clearly helps.

</details>

## 04. Hand-off through the state

**Agents don't talk to each other directly. One writes its result into the shared state; the next one reads it.**

```python
class BakeryState(TypedDict, total=False):   # total=False: keys can be filled in later
    message: str      # from the customer
    order: dict       # written by Sales & Support: name, item, qty, date, eggless, total
    approved: bool    # written by the owner-approval step
    reply: str        # written by Operations (or the decline step)
```

The hand-off is the `order` key. Sales & Support fills it with a **checked** draft (Pydantic, Day 4); Operations trusts that shape and only saves it. Deciding exactly what crosses the boundary is the most important design choice in a multi-agent system.

> **Real world**
> In a hospital, the doctor doesn't phone the pharmacist about every patient. The prescription (a fixed format: medicine, dose, days) is the hand-off. If it's clear and complete, the pharmacy can work without asking questions.

> **Analogy**
> A **relay race baton**: the runners never talk; they pass the baton. Drop it, or pass the wrong thing, and the next runner can't do their part.

> **Remember**
> - Hand-off = one agent writes a key in the state, the next reads it.
> - Make the hand-off a checked, fixed shape (Pydantic) so the next agent doesn't have to guess.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. How does Operations know what Sales & Support prepared?**

- A. Sales sends it an email
- B. It reads the `order` key that Sales wrote into the shared state ✅
- C. It asks the customer again
- D. The model remembers

*Why:* The state is the shared record. One node writes, the next node reads.

**2. Why check the draft order with Pydantic before the hand-off?**

- A. LangGraph requires Pydantic
- B. To make it faster
- C. So the owner doesn't need to approve
- D. So the owner and Operations always receive complete, correctly typed details ✅

*Why:* A clean baton: the owner sees a clear summary, and Operations can save it without guessing.

</details>

## 05. Checkpoints: save, pause, resume

**A checkpointer saves the state after every step, under a thread_id. That's what lets a graph pause, wait, and continue exactly where it stopped.**

```python
from langgraph.checkpoint.memory import InMemorySaver

graph = builder.compile(checkpointer=InMemorySaver())     # save after every step
config = {"configurable": {"thread_id": "order-ravi-1"}}  # which saved run this is
graph.invoke({"message": "..."}, config)
```

You met checkpointers on Day 5 for conversation memory. Here they do a second job: if the graph stops in the middle (to wait for the owner, or because of a crash), the saved state lets it carry on later **without redoing the earlier steps**. `InMemorySaver` is fine for class; real deployments use a checkpointer that saves to a database, so pauses survive restarts.

> **Real world**
> When an online form saves your progress, you can close the browser and come back tomorrow to the same page. Banking apps do the same during long applications. Checkpoints give your graph that "continue where you left off".

> **Analogy**
> **Saving a video game.** Without a save, a power cut sends you back to level 1. With a save at every level, you continue from the last one.

> **Remember**
> - `compile(checkpointer=...)` + a `thread_id` in the config.
> - Saved after every step → the graph can pause and resume. Use a durable saver in production.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. What does a checkpointer save?**

- A. The graph's state after each step, under a thread_id ✅
- B. The model's weights
- C. Your Python files
- D. The API key

*Why:* It stores the state at each step so a run can be paused and picked up later.

**2. To continue a paused run, what must be the same as before?**

- A. The temperature
- B. The customer's message
- C. The `thread_id` in the config ✅
- D. The time of day

*Why:* The thread_id tells LangGraph which saved run to load. A new id starts a new run.

</details>

## 06. Human in the loop: what must the owner approve?

**Let the agent prepare; let a human decide anything that costs money, reaches a customer or can't be undone.**

| Needs approval | No approval needed |
|---|---|
| Confirming and saving an order | Answering "do you make eggless?" |
| Giving a discount | Quoting the menu price |
| Sending an invoice email (Day 9) | Checking opening hours |
| Posting an offer on social media (Day 8) | Drafting that post for the owner to see |

A good approval request is **short and complete**: who, what, how many, when, how much, in one line, with a clear yes/no. If the owner has to scroll or guess, approvals become slow and careless.

> **Real world**
> Bank transfers above a limit wait for an OTP from you; companies make purchases above an amount wait for a manager's sign-off. The system does the preparation; a person makes the final call on what matters.

> **Analogy**
> A **chartered accountant prepares your tax return**, but you sign it. Their work saves your time; your signature keeps you in control.

> **Remember**
> - Approve: money, customer-facing messages, anything hard to undo.
> - Make each request one clear line with yes / no.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. Which Sweet Crumbs action most needs the owner's approval?**

- A. Telling a customer the shop opens at 9 am
- B. Giving a customer 20% off a bulk order ✅
- C. Explaining what a plum cake is
- D. Searching the FAQs

*Why:* A discount costs the owner money. Facts and searches are safe to automate.

**2. Which approval message is best for a busy owner?**

- A. "Please review the attached conversation."
- B. "An order came in."
- C. The full chat history with the customer
- D. "Approve? Ravi · 2 eggless plum cakes · 24 Dec · Rs 1,000 (yes / no)" ✅

*Why:* One line with every detail needed to decide, and a clear yes/no.

</details>

## 07. `interrupt()` and resume: stop, ask, continue

**Inside a node, `interrupt(...)` pauses the graph and hands a question to your program. Later, `Command(resume=...)` passes the answer back and the graph continues.**

```python
from langgraph.types import interrupt, Command

def owner_approval(state: BakeryState) -> dict:
    decision = interrupt({"question": "Approve this order?", "order": state["order"]})
    return {"approved": decision == "yes"}       # decision = what the owner answered

# --- in app.py ---
result = graph.invoke({"message": msg}, config)  # runs until the interrupt, then stops
if "__interrupt__" in result:
    print(result["__interrupt__"][0].value)      # the question and the order
    answer = input("Approve? (yes/no): ")
    result = graph.invoke(Command(resume=answer), config)   # same config = same thread
print(result["reply"])
```

| Rule | Why |
|---|---|
| Compile with a **checkpointer** | The paused state has to be saved somewhere |
| Resume with the **same thread_id** | That's how LangGraph finds the paused run |
| Keep code **before** `interrupt()` safe to repeat | On resume, the node runs again from its first line. Don't save or send anything before the interrupt in the same node |

> **Real world**
> A UPI collect request is an interrupt: the payment flow stops on your phone, waits for you to approve or decline, and then continues. Nothing moves until you answer.

> **Analogy**
> A **file waiting on the manager's desk** for a signature. Work on it stops. When the signature arrives, it continues from that page, not from the beginning.

> **Remember**
> - `interrupt(payload)` pauses; the result has `"__interrupt__"`.
> - `graph.invoke(Command(resume=answer), config)` continues; the answer becomes the return value of `interrupt()`.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. After `interrupt()` pauses the graph, how do you continue it?**

- A. Call `graph.invoke` with the original message again
- B. Restart Python
- C. `graph.invoke(Command(resume="yes"), config)` with the same config ✅
- D. It continues by itself after 10 seconds

*Why:* Command(resume=...) carries the answer; the same thread_id finds the paused run.

**2. A node saves the order to the file and *then* calls `interrupt()`. What goes wrong?**

- A. Nothing
- B. On resume the node runs again from the top, so the order is saved twice, and saved before approval ✅
- C. The interrupt is ignored
- D. The graph can't compile

*Why:* Code before `interrupt()` runs again on resume. Put saving in a separate node after approval.

</details>

## 08. The approval graph: Sales → owner → Operations

**Four nodes and one decision: Sales prepares, the owner decides, then Operations saves, or a polite decline goes out.**

*Diagram: The rule "nothing is saved without the owner's yes" is now built into the shape of the graph, not just written in a prompt.*

> **Real world**
> Expense apps in companies work like this: an employee submits, the app checks the format, a manager approves or rejects, and only approved claims go to accounts for payment. Each step is a node; the approval is an interrupt.

> **Analogy**
> A **cheque book with a signature box**: the clerk fills in the details, the owner signs (or tears it up), and only signed cheques go to the bank.

> **Remember**
> - Safety rules belong in the graph's shape: no edge to `operations` except through approval.
> - Saving happens in its own node *after* the interrupt.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. Why is "no save without approval" safer in the graph than as a prompt rule?**

- A. A model can ignore a prompt rule, but it can't skip an edge that doesn't exist ✅
- B. Prompts can't contain rules
- C. Graphs are faster
- D. There's no difference

*Why:* The only path to `operations` goes through `owner_approval`. The structure enforces the rule.

**2. The owner answers "no". Which node runs next?**

- A. `operations`
- B. `sales` again
- C. `decline` ✅
- D. None; the graph crashes

*Why:* The conditional edge after approval sends "no" to decline, which replies politely and ends.

</details>

## Today's build: the approval graph in VS Code

Create the folder `my-ai-workforce`, open it in VS Code (File → Open Folder), and create the files below. Put `requirements.txt`, `.gitignore` and `.env` in first (topic 2), then set up `.venv` and install.

### File 1 · tools.py: the model, the menu and saving

```python
import csv, os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()                                   # reads GROQ_API_KEY from .env
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}

def save_order(order: dict, path: str = "data/orders.csv") -> None:
    """Append one approved order to the orders file."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "item", "qty", "date", "eggless", "total"])
        if is_new:
            writer.writeheader()
        writer.writerow(order)
```

For today, approved orders go into `data/orders.csv`. On Day 9 they go to Google Sheets, using a service-account key file instead of the Colab sign-in.

### File 2 · graph.py: state, nodes and the approval step

```python
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from tools import llm, MENU, save_order

class Order(BaseModel):
    """A cake order taken from a customer's message."""
    name: str = Field(description="Customer's first name")
    item: Literal["plum cake", "chocolate cake", "cupcake"] = Field(description="Menu item")
    qty: int = Field(description="How many", ge=1)
    date: str = Field(description="Pickup date as the customer said it")
    eggless: bool = Field(description="True if the customer asked for eggless")

class BakeryState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    reply: str

extractor = llm.with_structured_output(Order)

def sales(state: BakeryState) -> dict:                 # Sales & Support: prepare a draft
    order = extractor.invoke(state["message"])
    return {"order": {**order.model_dump(), "total": MENU[order.item] * order.qty}}

def owner_approval(state: BakeryState) -> dict:        # pause and ask the owner
    decision = interrupt({"question": "Approve this order?", "order": state["order"]})
    return {"approved": str(decision).strip().lower() in ("yes", "y")}

def operations(state: BakeryState) -> dict:            # Operations: save only after a yes
    o = state["order"]
    save_order(o)
    return {"reply": f"Confirmed, {o['name']}! {o['qty']} x {o['item']} for {o['date']}, Rs {o['total']}."}

def decline(state: BakeryState) -> dict:
    return {"reply": "Sorry, we can't confirm this order right now. The owner will contact you shortly."}

def after_approval(state: BakeryState) -> str:
    return "operations" if state["approved"] else "decline"

builder = StateGraph(BakeryState)
builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)
builder.add_edge(START, "sales")
builder.add_edge("sales", "owner_approval")
builder.add_conditional_edges("owner_approval", after_approval,
                              {"operations": "operations", "decline": "decline"})
builder.add_edge("operations", END)
builder.add_edge("decline", END)
graph = builder.compile(checkpointer=InMemorySaver())
```

### File 3 · app.py: run it from the terminal

```python
import uuid
from langgraph.types import Command
from graph import graph

while True:
    msg = input("\nCustomer (or 'quit'): ").strip()
    if msg.lower() == "quit":
        break
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}   # one thread per order
    try:
        result = graph.invoke({"message": msg}, config)
        if "__interrupt__" in result:
            order = result["__interrupt__"][0].value["order"]
            print(f"OWNER, approve? {order['name']} · {order['qty']} x {order['item']} · "
                  f"{order['date']} · eggless={order['eggless']} · Rs {order['total']}")
            answer = input("yes / no: ")
            result = graph.invoke(Command(resume=answer), config)
        print("Bot:", result["reply"])
    except Exception as e:
        print("Bot: Sorry, I couldn't read that order. Please send name, item, quantity and date.")
        print("   (error:", e, ")")
```

```bash
python app.py
```

> **Test it like the owner**
> Send "I'm Ravi, 2 eggless plum cakes for 24 Dec" and answer **yes**: check `data/orders.csv`. Send another and answer **no**: the file must not change. Then send "3 donuts for Friday": the Pydantic check should stop it before the owner is even asked.

> **Keep in mind**
> Sales & Support here is a simple extraction step, so a message with missing details goes to the error message. On Day 8 it becomes a full agent that asks for missing details, answers questions with the Day 5 tools, and works under a supervisor.

### Your 50%: do it yourself

1. **Your project:** create the folder, `.gitignore`, `.env` and `.venv` for your own business, and push it to GitHub. Check on GitHub that `.env` is **not** there.
2. **Your split:** write one sentence each for your two roles (who talks to the customer, who records or acts).
3. **Your hand-off:** write the Pydantic model that crosses between them.
4. **Your approval:** build the four-node graph for your business and test both the yes and the no path.
5. **Break it on purpose:** move `save_order` above `interrupt()` in the approval node, approve once, and count the rows in the file. Explain what happened, then move it back.

> **Before Day 8**
> For your business, write a one-line job for three roles: one that brings customers in (marketing), one that talks to them (sales and support) and one that records and delivers (operations). Tomorrow they become three agents under one supervisor.

## Summary: Day 7 in one table

| Idea | One line | Analogy |
|---|---|---|
| Colab → VS Code | A real folder, terminal, `.env` | Practice kitchen → your own shop |
| venv and secrets | Own libraries; `.gitignore` before the first commit | Pencil box and locker key |
| Splitting agents | Different tools, rules, permissions or a human in between | Hiring a second person |
| Hand-off | One node writes a checked key; the next reads it | Relay baton |
| Checkpoints | State saved after every step, by thread_id | Saving a video game |
| Human in the loop | Approve money, customer messages, the irreversible | CA prepares, you sign |
| interrupt / resume | Pause with a question; continue with Command(resume=...) | File on the manager's desk |
| Approval graph | No path to saving except through approval | Cheque with a signature box |

