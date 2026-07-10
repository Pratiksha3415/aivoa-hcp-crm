# AIVOA HCP CRM — Log Interaction Module

An AI-first CRM module for pharmaceutical field reps to log interactions with
Healthcare Professionals (HCPs), via a **structured form** or a **conversational
chat interface** backed by a LangGraph agent + Groq LLM.

Built for the AIVOA Round 1 technical assignment.

---

## 1. Architecture Overview

```
┌─────────────────────────┐        ┌──────────────────────────────┐
│   React + Redux (Vite)  │  REST  │        FastAPI backend        │
│                          │◄──────►│                                │
│ - HCP sidebar            │  /api  │  /api/hcps                    │
│ - Log Interaction screen │        │  /api/interactions (CRUD)     │
│   - Structured Form      │        │  /api/chat  ──► LangGraph agent│
│   - Chat mode            │        │                 │             │
│ - Interaction history    │        │                 ▼             │
└─────────────────────────┘        │        ┌──────────────────┐   │
                                    │        │  Groq LLM         │   │
                                    │        │  (gemma2-9b-it)   │   │
                                    │        └──────────────────┘   │
                                    │                 │             │
                                    │                 ▼             │
                                    │   5 Agent Tools (see below)   │
                                    │                 │             │
                                    │                 ▼             │
                                    │      SQLAlchemy → Postgres/   │
                                    │           MySQL/SQLite        │
                                    └──────────────────────────────┘
```

Both the form and the chat write to the **same** `Interaction` table — the chat
path just gets there via the LLM extracting structured fields from free text,
instead of the rep filling them in by hand.

---

## 2. Role of the LangGraph Agent

The **HCP Interaction Agent** sits between the rep's natural-language input (in
the Conversational mode of the Log Interaction screen) and the CRM's structured
data model. Concretely, it:

1. **Interprets intent** — decides whether the rep is trying to log a new
   interaction, edit a previous one, ask about HCP history, set a follow-up, or
   flag a compliance concern.
2. **Extracts structure from free text** — pulls out topics discussed, samples
   given, sentiment, and channel from a rep's casual description ("met Dr. Rao
   today, she liked the new dosing data, left 20 samples, follow up in 2
   weeks") so the CRM ends up with clean, queryable fields even though the rep
   never touched a form.
3. **Calls the right tool(s)**, in a ReAct loop (`agent → tool → agent → ...`
   until it has a final answer), and confirms back to the rep in plain
   language what was logged or changed.
4. **Keeps the record auditable** — because this is a regulated industry
   (pharma/life sciences), every chat-originated interaction is still stored as
   a normal structured `Interaction` row, and can optionally be run through the
   compliance-check tool, so nothing "disappears" into an unstructured chat log.

This means reps get the flexibility of talking naturally, while the business
still gets structured, reportable, compliant CRM data.

---

## 3. The 5 LangGraph Agent Tools

All tools live in [`backend/app/agent/tools.py`](backend/app/agent/tools.py).

### 1. `log_interaction` *(required)*
Takes the rep's raw free-text note plus an `hcp_id`. Sends the note to the Groq
LLM with an extraction prompt that returns strict JSON for `topics_discussed`,
`samples_given`, `sentiment`, `channel`, and `follow_up_notes`. Creates a new
`Interaction` row from the result and returns it. This is the core "chat → CRM
record" bridge.

### 2. `edit_interaction` *(required)*
Takes an `interaction_id` and a JSON string of field updates (e.g. rep says "actually
change that to negative sentiment, she wants more efficacy data first"). Looks
up the record, applies only the allow-listed fields, and persists the change —
so a rep can correct a logged entry conversationally instead of re-opening a form.

### 3. `fetch_hcp_history`
Given an `hcp_id`, returns the N most recent past interactions. Lets the agent
(and the rep) get context — "what did we discuss with Dr. Mehta last time?" —
before logging today's visit, so follow-ups build on prior context instead of
starting from zero.

### 4. `schedule_followup`
Attaches a follow-up date + note to an interaction (e.g. "remind me to share the
Phase III data with her next month"). This is what turns a logged interaction
into a next action for the rep, rather than a dead record.

### 5. `flag_compliance_issue`
Sends an interaction's notes to the LLM with a compliance-review prompt that
checks for off-label promotion, unsubstantiated claims, or improper inducements
— all real regulatory risks in pharma sales — and sets a `compliance_flag` +
reason on the record if something looks risky. Surfaces regulatory risk at the
point of logging rather than at audit time.

---

## 4. Tech Stack

| Layer | Choice |
|---|---|
| Frontend | React 18 + Redux Toolkit + Vite |
| Backend | FastAPI (Python) |
| AI orchestration | LangGraph (ReAct-style agent graph) |
| LLM | Groq — `gemma2-9b-it` (configurable via `.env`) |
| Database | SQLAlchemy ORM — works with Postgres, MySQL, or SQLite |
| Font | Google Inter |

---

## 5. Running Locally

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env and set GROQ_API_KEY (get one free at https://console.groq.com/keys)
# DATABASE_URL defaults to local SQLite — swap in a Postgres/MySQL URL if you have one running

python seed.py                  # adds 3 demo HCPs so there's data to log against
uvicorn app.main:app --reload --port 8000
```

The API is now live at `http://localhost:8000` (interactive docs at `/docs`).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` calls to the backend on port
8000 (see `vite.config.js`), so no CORS config is needed in dev.

### Using Postgres/MySQL instead of SQLite

Just change `DATABASE_URL` in `backend/.env`, e.g.:

```
# Postgres
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/hcp_crm

# MySQL
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/hcp_crm
```

Tables are auto-created on startup via `Base.metadata.create_all`.

---

## 6. Project Structure

```
hcp-crm/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, router registration
│   │   ├── database.py          # SQLAlchemy engine/session
│   │   ├── models.py            # HCP, Interaction ORM models
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── agent/
│   │   │   ├── llm.py           # Groq LLM client
│   │   │   ├── tools.py         # The 5 LangGraph tools
│   │   │   └── graph.py         # LangGraph ReAct agent graph
│   │   └── routers/
│   │       ├── hcps.py          # HCP CRUD
│   │       ├── interactions.py  # Interaction CRUD (form path)
│   │       └── chat.py          # Chat endpoint (agent path)
│   ├── seed.py                  # Demo data seeder
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── main.jsx
    │   ├── App.jsx
    │   ├── index.css            # Design tokens + styles
    │   ├── api/client.js        # fetch wrapper for backend REST API
    │   ├── store/
    │   │   ├── store.js
    │   │   └── slices/          # hcpSlice, interactionsSlice, chatSlice
    │   └── components/
    │       ├── HCPSidebar.jsx
    │       ├── LogInteractionScreen.jsx   # the required screen
    │       ├── ModeToggle.jsx             # Form ⇄ Chat switch
    │       ├── InteractionForm.jsx        # structured form path
    │       ├── ChatInterface.jsx          # conversational path
    │       └── InteractionList.jsx        # interaction history
    ├── index.html
    ├── package.json
    └── vite.config.js
```

---

## 7. Trying the Chat Mode

With both servers running, select an HCP in the sidebar, switch to
**Conversational** mode, and try messages like:

- *"Met Dr. Rao today, discussed the new dosing guidelines for Drug X, she was
  positive about it, left 20 sample units. Follow up in 2 weeks with the trial
  data."* → triggers `log_interaction`
- *"What did we talk about with her last time?"* → triggers `fetch_hcp_history`
- *"Actually change that sentiment to neutral, she wants to see more data
  first."* → triggers `edit_interaction`
- *"Remind me to follow up on August 1st with the Phase III results."* →
  triggers `schedule_followup`

---

## 8. Notes on the Assignment Brief

- The structured form and chat interface both write to the same underlying
  `Interaction` model, satisfying the "flexibility to log via either" requirement.
- All 5 required LangGraph tools are implemented and independently callable —
  see the demo video for a live walkthrough of each.
- The compliance-flagging tool reflects AIVOA's stated focus on regulated
  industries (compliance verification is called out directly in their company
  description).
