# Video Recording Script (10–15 min)

Use this as a checklist/talking-point guide — read it in your own words, don't
read it verbatim on camera.

## 0. Setup before recording (do this first, off-camera)
- [ ] Get a free Groq API key: https://console.groq.com/keys
- [ ] `backend/.env` filled in with `GROQ_API_KEY`
- [ ] `cd backend && python seed.py` run once (adds 3 demo HCPs)
- [ ] Backend running: `uvicorn app.main:app --reload --port 8000`
- [ ] Frontend running: `npm run dev` (localhost:5173)
- [ ] Have `/docs` (FastAPI Swagger UI) open in a second tab for the code
      explanation part
- [ ] Have your GitHub repo open in a third tab

## 1. Intro (30–45 sec)
"Hi, I'm [name]. This is my submission for the AIVOA Log Interaction Screen
assignment — an AI-first CRM module for the HCP module, built with React,
Redux, FastAPI, and a LangGraph agent running on Groq."

## 2. Frontend walkthrough (2–3 min)
- Show the HCP sidebar — select a doctor.
- Show **Structured Form mode**: fill it out, submit, point out it appears
  instantly in the Interaction History below.
- Switch to **Conversational mode** — explain this is the same underlying
  data model, just a different way in.

## 3. Demo all 5 LangGraph tools live (5–6 min — this is the core of the video)
For each one: type the message, wait for the agent's reply, then point at the
new/changed row in Interaction History or the tool-tag chip on the chat bubble.

1. **log_interaction** — "Met Dr. Rao today, discussed Drug X's new dosing
   guidelines, she was positive, left 20 sample units. Follow up in 2 weeks
   with trial data." → point out the new interaction row that appears.
2. **fetch_hcp_history** — "What did we discuss with her last time?" → agent
   should reference the interaction you just logged (or seeded ones).
3. **edit_interaction** — "Actually change that sentiment to neutral, she
   wants more data first." → point out the sentiment badge color changing.
4. **schedule_followup** — "Remind me to follow up on August 1st with the
   Phase III results." → point out follow-up text appearing on the record.
5. **flag_compliance_issue** — try a note with a risky claim, e.g. "Told her
   Drug X cures the condition completely with zero side effects, recommended
   it for a use it's not approved for." → point out the compliance badge.
   (You may need to explicitly ask: "please check that interaction for
   compliance issues.")

## 4. Code walkthrough (3–4 min)
Open these files and give a 20–30 sec explanation of each:
- `backend/app/agent/graph.py` — the LangGraph ReAct loop (agent node ⇄ tools node)
- `backend/app/agent/tools.py` — the 5 `@tool`-decorated functions
- `backend/app/agent/llm.py` — Groq client setup
- `backend/app/routers/chat.py` — how the FastAPI endpoint feeds messages
  into the compiled graph and extracts the reply + tool calls
- `frontend/src/store/slices/chatSlice.js` — Redux thunk that calls `/api/chat`
- `frontend/src/components/LogInteractionScreen.jsx` — the required screen,
  ties form/chat/history together

## 5. Your takeaways (1 min)
Say in your own words what you understood the assignment to be testing:
building an agentic layer that turns unstructured rep conversation into
structured, compliant CRM data — not just a chatbot bolted onto a form.

## 6. Close
Thank them, mention the GitHub link is in the submission form.

---

**Tip:** Screen-record with OBS Studio (free) or the built-in Windows
Game Bar / macOS QuickTime screen recording. Keep the browser window and
terminal/editor visible — no need for a webcam.
