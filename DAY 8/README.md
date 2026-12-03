# An AI workforce with a supervisor

*Ai Agents Workshop · Level 3 Multi-agent · Day 8 (session 3 of 3) · Offline lab*

Today Sweet Crumbs gets its full team: **Marketing**, **Sales & Support** and **Operations**, managed by a **supervisor** that decides who works next. You design the team on paper first (role cards and a shared-state contract), then build it, keep it from looping forever, and log every step. One customer message goes all the way: enquiry → quote → owner approval → order → invoice.

**2 hours** · 1 session · Trainer **50%** · Students **50%** · Runs in **VS Code** · Case study: **Sweet Crumbs Home Bakery**

---

## Today at a glance

Topics 1–4 are **design**: who does what, and what they share. Topics 5–8 are **building and controlling** the team. Today ends Level 3 with the multi-agent sign-off.

1. **Design from the owner's problems** — Pain points become roles · 10 min
2. **Role cards** — A one-page job description · 10 min
3. **The shared-state contract** — Who reads and writes what · 10 min
4. **Project structure for a team** — One file per job · 10 min
5. **The supervisor pattern** — A manager in the middle · 15 min
6. **How the supervisor decides** — Code rules + model judgement · 15 min
7. **Loops and the recursion limit** — A safety stop · 10 min
8. **Logging and the full flow** — Enquiry to invoice · 15 min

> **Where we are in the case study**
> Day 7 built two roles with the owner's approval between them. Today: a third role (Marketing), a supervisor to coordinate all three, and an invoice at the end. After today, the workshop moves into the Capstone: connecting it to Telegram, Sheets and Gmail (Day 9), making it reliable (Day 10), testing (Day 11) and Demo Day (Day 12).

## 01. Design from the owner's problems, not from features

**Start by listing where the owner loses time or money. Group those problems; each group becomes one role.**

| Owner's problem | Group | Role |
|---|---|---|
| "I never have time to post the daily menu or festival offers" | Bringing customers in | **Marketing** |
| "I answer the same questions again and again, all day" | Talking to customers | **Sales & Support** |
| "Orders get lost in chat; I write them in a notebook" | Talking to customers | **Sales & Support** |
| "I type invoices late at night" | Recording and delivering | **Operations** |

Three clear roles beat five vague ones. If you can't explain a role's job in one sentence, it's either two roles or not needed.

> **Real world**
> Consultants who help small businesses automate start with the same question: "Where does your day go?" The answer, not the latest technology, decides what gets built.

> **Analogy**
> A **doctor diagnoses before prescribing**. Listing the owner's problems is the diagnosis; the roles are the prescription.

> **Remember**
> - Problems → groups → roles. Each role's job fits in one sentence.
> - Fewer, clearer roles are easier to build, test and explain.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. What should you list first when designing an AI workforce for a business?**

- A. The newest AI tools available
- B. How many agents you can build
- C. The model's features
- D. Where the owner loses time or money ✅

*Why:* Real problems decide the roles. Technology comes after.

**2. "Write festival offer posts" belongs to which Sweet Crumbs role?**

- A. Sales & Support
- B. Marketing ✅
- C. Operations
- D. Supervisor

*Why:* Bringing customers in is Marketing's job. The supervisor only decides who works next.

</details>

## 02. Role cards: a one-page job description per agent

**Before writing any code, fill one card per agent: its job, its tools, what it reads and writes, and what it must never do.**

|  | Marketing | Sales & Support | Operations |
|---|---|---|---|
| **Job** | Draft posts and offers for the owner | Answer customers; collect complete orders | Save approved orders; write invoices |
| **Tools** | None (writing only) | `get_price`, `is_open`, `search_faq` | `save_order` |
| **Reads** | `message` | `message` | `order` |
| **Writes** | `post`, `reply` | `reply`, `order` | `invoice`, `reply` |
| **Needs approval?** | Yes, before posting | Only for discounts | Yes, before saving (the owner-approval step) |
| **Never** | Invent prices or offers | Promise delivery times; save orders | Talk to customers about anything except the confirmation |

> **Real world**
> Every company writes job descriptions before hiring. The same discipline helps with agents: the role card becomes the agent's system prompt, its tool list and its tests.

> **Analogy**
> A **cricket team sheet**: opener, wicket-keeper, spinner. Everyone knows their position before the match, so nobody runs for the same catch.

> **Remember**
> - Job · tools · reads · writes · needs approval · never.
> - The "never" line is as important as the job line.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. Why does Marketing have no tools that send or post anything?**

- A. Its job is to draft; posting is public and needs the owner's approval ✅
- B. Marketing agents can't use tools
- C. To save tokens
- D. LangGraph doesn't allow it

*Why:* Give each agent only the tools its job needs. Public actions wait for a human.

**2. Two role cards both say "writes: reply and order". What's the risk?**

- A. None
- B. The model gets slower
- C. Both agents may overwrite the same order, and it's unclear who owns it ✅
- D. The graph won't draw

*Why:* Each important key should have one clear owner. Topic 3 checks this.

</details>

## 03. The shared-state contract

**Write down every key in the state, who writes it and who reads it. One writer per important key.**

```python
class TeamState(TypedDict, total=False):
    message: str      # written by: the app          read by: supervisor, sales, marketing
    reply: str        # written by: each agent        read by: the app (sent to the customer)
    order: dict       # written by: sales ONLY        read by: owner_approval, operations
    approved: bool    # written by: owner_approval    read by: supervisor
    invoice: str      # written by: operations ONLY   read by: the app
    post: str         # written by: marketing ONLY    read by: the owner
    done: list        # each agent adds its name      read by: supervisor
    next: str         # written by: supervisor ONLY   read by: the routing edge
```

> **Real world**
> In software teams, this is called an **interface** or **contract**: the agreed shape of data between parts. When everyone respects it, each part can be changed without breaking the others.

> **Analogy**
> A **college attendance register**: only the teacher writes attendance; students, parents and the office can read it. If everyone could write in it, nobody would trust it.

> **Remember**
> - Every key: one writer (for important keys), any number of readers.
> - The `done` list tells the supervisor who has already worked.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. Who should be the only writer of `order`?**

- A. Every agent
- B. Sales & Support ✅
- C. Marketing
- D. The supervisor

*Why:* Sales collects and checks the order; others only read it. One owner, no overwrites.

**2. What is the `done` list for?**

- A. Storing the customer's name
- B. Counting tokens
- C. Saving orders
- D. Telling the supervisor which agents have already worked on this request ✅

*Why:* It's the supervisor's progress check, and it helps stop agents being called again and again.

</details>

## 04. Project structure for a team

**One file per job keeps a growing team readable: tools in one place, agents in another, the supervisor and graph in a third.**

```text
my-ai-workforce/
├── app.py          # runs the team; handles owner approval in the terminal
├── team.py         # TeamState, supervisor, the graph
├── agents.py       # marketing, sales, owner_approval, operations, decline
├── tools.py        # llm, MENU, get_price, is_open, search_faq, save_order
├── requirements.txt · .env · .gitignore
├── data/           # orders.csv, chroma/
├── team.log        # what every agent did (topic 8)
└── tests/tests.csv
```

> **Real world**
> When a bug report says "invoices show the wrong total", a tidy project lets you open `agents.py`, find `operations`, and fix it in minutes. In one 600-line file, you'd search for half an hour.

> **Analogy**
> A **kitchen with labelled stations**: spices on one rack, vegetables in one fridge, utensils in one drawer. Anyone can find anything, even on their first day.

> **Remember**
> - `tools.py` → `agents.py` → `team.py` → `app.py`: each imports only from the files above it.
> - One job per file makes bugs easy to find.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. Where should the supervisor function live?**

- A. `tools.py`
- B. `.env`
- C. `team.py`, with the state and the graph ✅
- D. `requirements.txt`

*Why:* The supervisor coordinates the team, so it sits with the team's state and graph.

**2. Why shouldn't `tools.py` import from `team.py`?**

- A. Lower files shouldn't depend on higher ones; it can cause circular imports and tangled code ✅
- B. Python forbids importing
- C. It uses more tokens
- D. Git won't allow it

*Why:* Keep dependencies one way: tools ← agents ← team ← app. If two files import each other, Python can fail to load them.

</details>

## 05. The supervisor pattern

**A supervisor sits in the middle. After every step it looks at the state and decides who works next, or that the job is finished.**

*Diagram: Hub and spokes: every agent returns to the supervisor. The only way to operations is through owner_approval.*

> **Real world**
> In a restaurant kitchen, the **head chef** calls out each order to the right station (tandoor, curries, desserts), checks each plate when it comes back, and decides when the table's order is complete. The stations never talk to each other directly.

> **Analogy**
> A **cricket captain**: after every over, decides who bowls next. Bowlers don't pick themselves, and the captain declares when the innings is done.

> **Remember**
> - Supervisor → one agent → back to supervisor → … → FINISH.
> - Agents don't call each other; the supervisor coordinates through the state.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. After the sales agent finishes, where does control go?**

- A. Back to the supervisor, which decides what happens next ✅
- B. Straight to operations
- C. To marketing
- D. The graph always ends

*Why:* Every agent reports back. The supervisor is the only one who chooses the next step.

**2. In this design, can the supervisor send an order straight to operations, skipping the owner?**

- A. Yes, if the model decides to
- B. Yes, after 10 pm
- C. No: choosing "operations" always routes through owner_approval first ✅
- D. Only for small orders

*Why:* The routing map sends "operations" to the owner_approval node. The safety rule is in the graph, not in the supervisor's judgement.

</details>

## 06. How the supervisor decides: rules in code, judgement from the model

**Handle the obvious cases with plain code rules. Ask the model only when judgement is needed, and make it answer with a fixed list of choices.**

```python
class Decision(BaseModel):
    next: Literal["marketing", "sales", "operations", "FINISH"]
    reason: str = Field(description="One short reason")

decider = llm.with_structured_output(Decision)

def supervisor(state: TeamState) -> dict:
    done = state.get("done", [])
    # 1. Hard rules in code: always right, free, instant
    if "approved" in state:                          nxt, why = "FINISH", "order handled"
    elif "marketing" in done:                        nxt, why = "FINISH", "post drafted"
    elif "sales" in done and not state.get("order"): nxt, why = "FINISH", "customer answered"
    # 2. Judgement from the model: which job is this?
    else:
        summary = {"message": state["message"], "done": done, "has_order": "order" in state}
        d = decider.invoke([("system", SUPERVISOR_PROMPT), ("human", json.dumps(summary))])
        nxt, why = d.next, d.reason
    log.info("supervisor -> %s (%s)", nxt, why)
    return {"next": nxt}
```

Why both? A model can occasionally make an odd choice. Simple, certain rules ("once the order is approved or declined, finish") never do, and they cost no tokens. The model handles what rules can't: is this message a customer question, an order, or the owner asking for a post?

> **Real world**
> Banks approve small, routine transactions automatically by rules, and send unusual ones to a person for judgement. Good AI systems do the same: rules for the certain cases, the model for the uncertain ones.

> **Analogy**
> A **traffic signal plus a traffic police officer**: the signal handles normal traffic automatically; the officer steps in for the unusual jam.

> **Remember**
> - Code rules first (certain, free), model second (judgement).
> - The model chooses from a `Literal` list, and gives a short reason you can log.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. The order has been approved and saved. Who should decide that the request is finished?**

- A. The model, every time
- B. A simple code rule: if "approved" is in the state, FINISH ✅
- C. The customer
- D. Marketing

*Why:* It's certain, so a rule is safer and free. Save the model for real judgement.

**2. Why ask the supervisor model for a `reason` as well as `next`?**

- A. To make the answer longer
- B. LangGraph requires it
- C. The customer reads it
- D. It goes into the log, so you can see why a wrong choice was made ✅

*Why:* A one-line reason in the log turns "it went wrong" into "it thought this was an owner request".

</details>

## 07. Loops and the recursion limit

**A supervisor graph is a loop. If the supervisor keeps choosing agents, it never ends. A recursion limit stops it after a set number of steps.**

```python
from langgraph.errors import GraphRecursionError

config = {"configurable": {"thread_id": tid}, "recursion_limit": 15}   # NOT inside "configurable"
try:
    result = graph.invoke({"message": msg, "done": []}, config)
except GraphRecursionError:
    reply = "Sorry, that took longer than expected. The owner will reply to you personally."
```

LangGraph counts steps, and when the count reaches the limit it raises `GraphRecursionError`. The default limit is very high, so set your own small one: a normal Sweet Crumbs request takes about 6–8 steps, so 15 leaves room while still catching a runaway loop quickly. Three habits prevent loops in the first place: the `done` list, code rules that finish, and agents that act once per request.

> **Real world**
> Phone menus that send you round in circles ("press 1… press 9 to return to the main menu") are a human version of this bug. Good support lines transfer you to a person after a few loops. Your recursion limit is that "transfer to a person".

> **Analogy**
> A **fuse in your house**: you hope it never blows, but if something goes wrong it cuts the power before the wiring burns.

> **Remember**
> - `"recursion_limit"` is a top-level config key; catch `GraphRecursionError` and reply politely.
> - Prevent loops with the done list and code rules; the limit is the last safety net.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. Where does `recursion_limit` go?**

- A. Inside `"configurable"` next to `thread_id`
- B. In the system prompt
- C. As its own key in the config: `{"configurable": {...}, "recursion_limit": 15}` ✅
- D. In `.env`

*Why:* It's a standalone config key, not part of `configurable`.

**2. What is the main cost of a supervisor loop that never ends?**

- A. Every round is another model call: wasted tokens and a customer left waiting ✅
- B. The laptop catches fire
- C. Nothing; it stops by itself quickly
- D. The .env file is deleted

*Why:* Loops burn tokens and rate limits. A small recursion limit stops them early.

</details>

## 08. Logging and the full flow: enquiry to invoice

**With several agents, you need a written record of who did what. Python's `logging` writes every step to the screen and to a file.**

```python
import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()])
log = logging.getLogger("team")

log.info("sales: order=%s", order)            # inside each agent: one line per action
```

`print` disappears when the terminal closes; a log file stays. When the owner asks "why did Ravi get two invoices?", `team.log` answers in seconds. Log the **decision and the reason**, never API keys or full customer phone numbers.

> **Real world**
> Payment apps keep a log of every step of every transaction. When something goes wrong, support teams search the log, not people's memories. Your `team.log` is the same for the bakery's AI team.

> **Analogy**
> An aeroplane's **black box**: it records everything quietly, and you only read it when you need to know exactly what happened.

> **Remember**
> - One log line per decision or action, with the reason.
> - Never log secrets. Keep `team.log` out of Git if it contains customer details.

<details>
<summary><b>Check yourself</b> (click for answers)</summary>

**1. Why use a log file instead of only `print`?**

- A. Log files make the model smarter
- B. The record stays after the program stops, so you can check later what happened ✅
- C. print doesn't work in VS Code
- D. Logs are sent to the customer

*Why:* Logs are your black box. Prints vanish with the terminal.

**2. Which should you **never** write to the log?**

- A. "supervisor -> sales (customer question)"
- B. "owner_approval: approved"
- C. The Groq API key ✅
- D. "operations: invoiced Rs 1,000"

*Why:* Logs are read by many people and kept for a long time. Secrets never go in them.

</details>

## Today's build: the Sweet Crumbs team in VS Code

Continue in your Day 7 project. Update `tools.py`, then add `agents.py` and `team.py`, and replace `app.py`.

### File 1 · tools.py: add the Day 4–5 tools

```python
# ...keep load_dotenv, llm, MENU and save_order from Day 7, then add:
import chromadb
from langchain.tools import tool

HOURS = {...}     # copy from Day 4
FAQS = {...}      # copy the 12 facts from Day 5

client = chromadb.PersistentClient(path="data/chroma")        # saved on disk this time
faq = client.get_or_create_collection(name="sweet_crumbs_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))

# copy get_price, is_open and search_faq (with @tool) from Day 4–5
```

### File 2 · agents.py: the three roles and the approval step

```python
import logging
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt
from tools import llm, MENU, get_price, is_open, search_faq, save_order

log = logging.getLogger("team")

class Order(BaseModel):
    name: str = Field(description="Customer's first name")
    item: Literal["plum cake", "chocolate cake", "cupcake"] = Field(description="Menu item")
    qty: int = Field(description="How many", ge=1)
    date: str = Field(description="Pickup date as the customer said it")
    eggless: bool = Field(description="True if the customer asked for eggless")

class OrderCheck(BaseModel):
    complete: bool = Field(description="True only if name, item, quantity and pickup date are ALL given")
    order: Optional[Order] = Field(default=None, description="Fill only when complete is true")

SALES_PROMPT = """You are Sales & Support for Sweet Crumbs Home Bakery.
Use get_price, is_open and search_faq; never guess. If the customer wants to order,
make sure you have name, item, quantity, pickup date and eggless; ask for anything missing.
When an order is complete, tell them the total and that the owner will confirm it. Under 60 words."""

sales_agent = create_agent(model=llm, tools=[get_price, is_open, search_faq], system_prompt=SALES_PROMPT)
checker = llm.with_structured_output(OrderCheck)

def sales(state: dict) -> dict:
    result = sales_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    update = {"reply": result["messages"][-1].content, "done": state.get("done", []) + ["sales"]}
    check = checker.invoke(state["message"])
    if check.complete and check.order:
        o = check.order.model_dump()
        o["total"] = MENU[o["item"]] * o["qty"]
        update["order"] = o
    log.info("sales: order=%s", update.get("order"))
    return update

def marketing(state: dict) -> dict:
    post = llm.invoke([
        ("system", "You write short, warm Instagram posts for Sweet Crumbs Home Bakery. "
                   "Under 40 words. Never invent prices or offers the owner didn't give."),
        ("human", state["message"])]).content
    log.info("marketing: draft post written")
    return {"post": post, "reply": "Draft post for you to review:\n" + post,
            "done": state.get("done", []) + ["marketing"]}

def owner_approval(state: dict) -> dict:
    decision = interrupt({"question": "Approve this order?", "order": state["order"]})
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("owner_approval: approved=%s", approved)
    return {"approved": approved}

def operations(state: dict) -> dict:
    o = state["order"]
    save_order(o)
    invoice = (f"INVOICE · Sweet Crumbs Home Bakery\n{o['name']} · {o['qty']} x {o['item']}"
               f"{' (eggless)' if o['eggless'] else ''} · pickup {o['date']}\nTotal: Rs {o['total']}")
    log.info("operations: saved and invoiced Rs %s", o["total"])
    return {"invoice": invoice, "reply": f"Confirmed, {o['name']}!\n{invoice}",
            "done": state.get("done", []) + ["operations"]}

def decline(state: dict) -> dict:
    log.info("decline: owner said no")
    return {"reply": "Sorry, we can't confirm this order right now. The owner will contact you shortly."}
```

### File 3 · team.py: state, supervisor and graph

```python
import json, logging
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from tools import llm
from agents import sales, marketing, owner_approval, operations, decline

log = logging.getLogger("team")

class TeamState(TypedDict, total=False):
    message: str
    reply: str
    order: dict
    approved: bool
    invoice: str
    post: str
    done: list
    next: str

class Decision(BaseModel):
    next: Literal["marketing", "sales", "operations", "FINISH"]
    reason: str = Field(description="One short reason")

SUPERVISOR_PROMPT = """You manage the Sweet Crumbs team. Choose who works next.
- marketing: the OWNER asks for a post, offer or promotion text (messages starting "Owner:").
- sales: a CUSTOMER asks a question or wants to order.
- operations: a complete order exists (has_order is true) and hasn't been processed.
- FINISH: the request has been fully handled.
Each worker acts at most once per request."""

decider = llm.with_structured_output(Decision)

def supervisor(state: TeamState) -> dict:
    done = state.get("done", [])
    if "approved" in state:                          nxt, why = "FINISH", "order handled"
    elif "marketing" in done:                        nxt, why = "FINISH", "post drafted"
    elif "sales" in done and not state.get("order"): nxt, why = "FINISH", "customer answered"
    else:
        summary = {"message": state["message"], "done": done, "has_order": "order" in state}
        d = decider.invoke([("system", SUPERVISOR_PROMPT), ("human", json.dumps(summary))])
        nxt, why = d.next, d.reason
    log.info("supervisor -> %s (%s)", nxt, why)
    return {"next": nxt}

def route(state: TeamState) -> str:
    return state["next"]

def after_approval(state: TeamState) -> str:
    return "operations" if state["approved"] else "decline"

builder = StateGraph(TeamState)
for name, fn in [("supervisor", supervisor), ("sales", sales), ("marketing", marketing),
                 ("owner_approval", owner_approval), ("operations", operations), ("decline", decline)]:
    builder.add_node(name, fn)
builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", route, {
    "sales": "sales", "marketing": "marketing",
    "operations": "owner_approval",               # operations ALWAYS goes through the owner
    "FINISH": END})
builder.add_conditional_edges("owner_approval", after_approval,
                              {"operations": "operations", "decline": "decline"})
for name in ["sales", "marketing", "operations", "decline"]:
    builder.add_edge(name, "supervisor")         # everyone reports back
graph = builder.compile(checkpointer=InMemorySaver())
```

### File 4 · app.py: run the team

```python
import logging, uuid
from langgraph.types import Command
from langgraph.errors import GraphRecursionError

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()])
from team import graph

print("Type a customer message, or start with 'Owner:' for owner requests. 'quit' to stop.")
while True:
    msg = input("\n> ").strip()
    if msg.lower() == "quit":
        break
    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": 15}
    try:
        result = graph.invoke({"message": msg, "done": []}, config)
        if "__interrupt__" in result:
            o = result["__interrupt__"][0].value["order"]
            print(f"OWNER, approve? {o['name']} · {o['qty']} x {o['item']} · {o['date']} · Rs {o['total']}")
            result = graph.invoke(Command(resume=input("yes / no: ")), config)
        print("Bot:", result["reply"])
    except GraphRecursionError:
        print("Bot: Sorry, that took longer than expected. The owner will reply personally.")
    except Exception as e:
        logging.getLogger("team").exception("error")
        print("Bot: Sorry, something went wrong. Please try again.")
```

```bash
python app.py
```

> **Test it like the owner (multi-agent sign-off)**
> 1. "Do you deliver?" → sales answers, FINISH. No approval asked.
> 2. "I'm Ravi, 2 eggless plum cakes for 24 Dec" → sales → owner approval → **yes** → operations → invoice. A row appears in `data/orders.csv`.
> 3. Same order, answer **no** → decline. The file doesn't change.
> 4. "Owner: write a Diwali post for our plum cakes" → marketing → draft post.
> 5. Open `team.log`: every step and the supervisor's reasons are there.

### Your 50%: do it yourself

1. **Your role cards:** write the three cards for your business (job, tools, reads, writes, approval, never).
2. **Your contract:** write your `TypedDict` with a comment on every key: who writes, who reads.
3. **Your team:** build your three agents and the supervisor with code rules first.
4. **Break it on purpose:** remove the code rules from the supervisor and set `recursion_limit` to 6. Run an order. What happens, and what does `team.log` show?
5. **Sign-off:** run the five tests above for your business and push to GitHub (check `.env` and `team.log` aren't uploaded).

> **Before Day 9 (Capstone begins)**
> Create a Telegram account if you don't have one, and a Gmail account for the project with 2-Step Verification switched on (we'll make an App Password tomorrow). Tomorrow your team gets a real front door: customers message it on Telegram.

## Summary: Day 8 in one table

| Idea | One line | Analogy |
|---|---|---|
| Design from problems | Pain points → groups → roles | Diagnose before prescribing |
| Role cards | Job, tools, reads, writes, approval, never | Cricket team sheet |
| State contract | One writer per important key | Attendance register |
| Project structure | tools → agents → team → app | Labelled kitchen stations |
| Supervisor | Decides who's next; everyone reports back | Head chef / cricket captain |
| Deciding | Code rules first, model for judgement | Traffic signal + police officer |
| Recursion limit | Stop runaway loops; catch the error politely | A fuse |
| Logging | Every decision and reason, in a file | Aeroplane black box |

