# A demo project built for an AI complaint-handling use case

An AI-powered Customer Complaint Management System for the pharmaceutical manufacturing industry, built for the AIVOA AI Product Engineer (Interns) assessment.

Instead of manually filling out a complaint form, a QA/Customer Support user chats naturally with an AI Copilot (or uploads a complaint PDF). The AI extracts structured complaint data, auto-fills the complaint form, generates an initial risk assessment (severity, priority, root cause, next action), and lets the user review/edit before committing the record to the QMS database.

## Tech Stack

| Layer      | Technology |
|------------|------------|
| Frontend   | React (Vite) + Redux Toolkit + Axios |
| Backend    | FastAPI |
| AI Agent Framework | LangGraph |
| LLM        | Groq (`gemma2-9b-it`) |
| Database   | SQLite (SQLAlchemy ORM - swappable to PostgreSQL with a one-line config change) |
| PDF Parsing| pdfplumber |
| Font       | Google Inter |

## How it works

1. User types a natural-language complaint (or pastes an email) into the **AIVOA Copilot** chat panel, or uploads a complaint PDF.
2. The message (or extracted PDF text) is sent to the FastAPI backend, which runs it through a **LangGraph workflow**:
   - **Intent node** - decides if this is a brand-new complaint or a follow-up correction to one already on screen
   - **Extract node** (new complaints) - calls Groq to pull structured fields (customer, product, batch number, dates, category, description) out of free text
   - **Edit node** (follow-up corrections, e.g. "change quantity to 250") - updates only the referenced field(s), preserving everything else
   - **Risk assessment node** - generates severity, priority, possible root cause, suggested next action, and a summary
3. The structured data streams back and auto-fills the **Log Customer Complaint** form and **AI Copilot Risk Assessment** panel on the left.
4. The user can edit any field directly, or keep chatting with corrections.
5. Clicking **Commit to QMS Ledger** saves the final reviewed record to the database.

## Project Structure

```
aivoa-complaint-system/
├── backend/
│   ├── app/
│   │   ├── langgraph/
│   │   │   ├── state.py        # shared state schema for the graph
│   │   │   ├── nodes.py        # intent / extract / edit / risk node functions
│   │   │   ├── workflow.py     # graph wiring (StateGraph, routing)
│   │   │   └── groq_client.py  # Groq API wrapper with JSON parsing
│   │   ├── prompts/             # prompt templates used by the nodes
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py            # SQLAlchemy ORM model
│   │   ├── schemas.py           # Pydantic request/response schemas
│   │   ├── pdf_utils.py         # PDF text extraction
│   │   ├── routes.py            # API endpoints
│   │   └── main.py              # FastAPI app entry point
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/store.js               # Redux store
│   │   ├── features/
│   │   │   ├── complaint/complaintSlice.js
│   │   │   └── chat/chatSlice.js
│   │   ├── components/
│   │   │   ├── ComplaintForm.jsx
│   │   │   ├── RiskAssessmentPanel.jsx
│   │   │   ├── ChatPanel.jsx
│   │   │   └── Toast.jsx
│   │   ├── services/api.js            # Axios calls to the backend
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── .env.example
└── sample-data/
    ├── sample_complaint_1_discoloration.txt
    ├── sample_complaint_2_batch_mismatch.txt
    ├── sample_complaint_3_missing_print.txt
    └── sample_complaint_report.pdf
```

## Setup & Running Locally

### Prerequisites
- Python 3.10+
- Node.js 18+
- A Groq API key (create one at console.groq.com)

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and paste in your GROQ_API_KEY

uvicorn app.main:app --reload --port 8000
```

The API will be running at http://localhost:8000. Interactive docs at http://localhost:8000/docs.

### 2. Frontend

In a separate terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The app will be running at http://localhost:5173.

### 3. Try it out

- Paste one of the sample complaints from `sample-data/` into the chat, or upload `sample_complaint_report.pdf`.
- Watch the form and risk assessment panel auto-fill.
- Try a follow-up correction like "change the affected quantity to 15" and confirm only that field updates.
- Click **Commit to QMS Ledger** to save the complaint to the database.
- Check saved records: GET http://localhost:8000/api/complaints

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|--------------|
| POST | /api/chat | Send a chat message (new complaint or edit instruction) |
| POST | /api/upload-pdf | Upload a complaint PDF for extraction |
| POST | /api/complaints | Save (commit) a reviewed complaint |
| GET | /api/complaints | List all saved complaints |
| GET | /api/complaints/{id} | Get a single complaint |
| DELETE | /api/complaints/{id} | Delete a complaint |

## Switching to PostgreSQL

The app uses SQLAlchemy, so switching databases is a one-line change in `.env`:

```
# from:
DATABASE_URL=sqlite:///./complaints.db

# to:
DATABASE_URL=postgresql://username:password@localhost:5432/complaints_db
```

Then `pip install psycopg2-binary` and restart the backend - no other code changes needed.

## Notes on scope

This implementation focuses on the mandatory functionality demonstrated in the reference video: conversational complaint intake, PDF upload, AI-driven form auto-fill, editable AI risk assessment, natural-language field corrections, and persistence to a QMS-style ledger. Bonus features beyond this core scope can be layered on top of the existing LangGraph workflow (e.g. an additional completeness-check or duplicate-detection node inserted before the risk assessment node).
