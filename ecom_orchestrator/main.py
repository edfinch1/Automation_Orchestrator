import json
import os

from dotenv import load_dotenv

load_dotenv()  # Load .env before anything else

from fastapi import FastAPI, Header, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session

from database import get_db, WebhookLogs
from models import EcomWebhook
from utils import analyze_customer_intent

app = FastAPI(
    title="E-commerce Intelligence Orchestrator",
    description="Receives e-commerce webhooks, analyses customer intent with GPT-4o-mini, "
                "and stores structured intelligence in SQLite.",
    version="1.0.0",
)


@app.post("/webhook")
async def handle_ecom_webhook(
    payload: EcomWebhook,
    background_tasks: BackgroundTasks,
    x_webhook_token: str = Header(None),
    db: Session = Depends(get_db),
):
    """
    Receive an e-commerce webhook, validate the token,
    and enqueue AI analysis as a background task.
    """
    if x_webhook_token != os.getenv("WEBHOOK_SECRET_TOKEN"):
        raise HTTPException(status_code=403, detail="Unauthorized")

    def process_task():
        intelligence = analyze_customer_intent(payload)
        log = WebhookLogs(
            raw_payload=json.dumps(payload.model_dump()),
            intent=intelligence.intent,
            urgency=intelligence.urgency,
            analysis_summary=(
                f"[{intelligence.sentiment}] {intelligence.summary} "
                f"(VIP: {intelligence.is_vip})"
            ),
        )
        db.add(log)
        db.commit()

    background_tasks.add_task(process_task)
    return {"status": "received", "priority_scan": "initiated"}


@app.get("/health")
async def health():
    return {"status": "ok"}
