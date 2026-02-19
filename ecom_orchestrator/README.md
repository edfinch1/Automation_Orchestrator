# 📦 E-commerce Intelligence Orchestrator

A production-ready microservice that receives e-commerce webhooks, analyses customer intent with **GPT-4o-mini**, stores structured intelligence in **SQLite**, and surfaces insights on a **Streamlit** dashboard.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| API | FastAPI (async, BackgroundTasks) |
| AI | OpenAI GPT-4o-mini |
| Database | SQLAlchemy + SQLite |
| Dashboard | Streamlit |
| Notifications | Slack (optional) |

## Quick Start

```bash
# 1. Navigate into the project
cd ecom_orchestrator

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your OpenAI API key to .env
#    Edit .env and replace 'your-openai-api-key-here' with your real key

# 4. Run both servers simultaneously
uvicorn main:app --reload &
streamlit run dashboard.py
```

## Test Payload

```bash
curl -X POST http://localhost:8000/webhook \
  -H "X-Webhook-Token: dev-token-123" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_email": "angry_customer@gmail.com",
    "message": "My order #1234 never arrived and I want a refund NOW!",
    "lifetime_spend": 1500.00
  }'
```

## File Structure

```
ecom_orchestrator/
├── .env.example        # Safe-to-commit env template
├── .gitignore
├── README.md
├── requirements.txt
├── models.py           # Pydantic schemas
├── database.py         # SQLAlchemy ORM
├── main.py             # FastAPI webhook endpoint
├── dashboard.py        # Streamlit CX dashboard
└── utils.py            # GPT-4o-mini analysis + Slack stub
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/webhook` | Receive & analyse e-commerce events |
| GET | `/health` | Health check |
| GET | `/docs` | Interactive Swagger UI |
