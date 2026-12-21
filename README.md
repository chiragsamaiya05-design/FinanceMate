# FinanceMate – Agentic AI Personal Finance Assistant

FinanceMate is an AI-powered personal finance assistant built using Google's Agent Development Kit (ADK) and Groq LLM.

It allows users to manage expenses, retrieve financial records, analyse spending patterns and interact with their financial data using natural language.

## Tech Stack

- Python
- Google Agent Development Kit (ADK)
- Groq LLM – GPT-OSS-120B
- FastAPI
- Pydantic
- SQLite
- Pytest

## Architecture

```text
Client
  |
  v
FastAPI
  |
  v
FinanceMate Agent
  |
  v
Google ADK + Groq LLM
  |
  v
Agent Tools
  |
  +---- Add Expense
  |
  +---- Retrieve Expenses
  |
  +---- Analyse Expenses
  |
  v
SQLite Database
```

## Features

### AI Agent
- Natural language interaction.
- Tool selection and execution.
- Expense management.
- Financial analysis.

### Expense Management
- Add expenses.
- Retrieve recent expenses.
- Filter expenses by category.

### Financial Analysis
- Calculate total spending.
- Calculate average expenses.
- Category-wise spending.
- Identify highest spending category.
- Date-range analysis.

### API
- REST API using FastAPI.
- Structured request and response validation.
- Chat endpoint.
- Expense retrieval endpoint.
- AI usage endpoint.

### Usage Management
- Daily request limits.
- Monthly request limits.
- Token consumption tracking.
- Provider-level request protection.

## Project Structure

```text
financemate/
│
├── financemate_bot/
│   ├── __init__.py
│   ├── agent.py
│   ├── tools.py
│   └── connections.py
│
├── api/
│   ├── main.py
│   ├── routes/
│   ├── schemas/
│   └── services/
│
├── tests/
│   ├── test_expense.py
│   ├── test_usage.py
│   ├── test_agent_service.py
│   └── test_api.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd financemate
```

### 2. Create virtual environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit your API key.

### 5. Start the API

```bash
uvicorn api.main:app --reload
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/api/v1/chat` | Chat with FinanceMate |
| GET | `/api/v1/expenses` | Retrieve expenses |
| GET | `/api/v1/usage` | Retrieve AI usage |

## Example Chat Request

```json
{
  "user_id": "test_user_001",
  "message": "What can you help me with?",
  "session_id": null
}
```

## Testing
## Test Results

Automated testing using Pytest:

- API tests: 8 passed
- Finance tool tests: 6 passed
- Total: 14 passed

Execution time: 2.31 seconds.

```bash
python -m pytest tests/ -v
```

## Future Improvements

- Persistent conversation memory.
- Authentication and authorization.
- Multi-user financial data isolation.
- Advanced financial insights.
- Budget management.
- Improved token optimization.

## Project Status

FinanceMate MVP – Core functionality implemented.

- Agent integration: Complete
- Database integration: Complete
- FastAPI integration: Implemented
- Automated tests: 14 passed
- Documentation: Prepared
- Production readiness: Pending verification