import os
import json
import logging

import httpx
from openai import OpenAI
from models import AIIntelligence, EcomWebhook

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
logger = logging.getLogger(__name__)


def notify_team(intelligence: AIIntelligence, email: str):
    """
    Plug-and-play notification logic.
    To enable Slack: Add SLACK_WEBHOOK_URL to .env
    """
    slack_url = os.getenv("SLACK_WEBHOOK_URL")
    message = (
        f"🚨 *VIP ALERT*: {email}\n"
        f"Intent: {intelligence.intent}\n"
        f"Summary: {intelligence.summary}"
    )

    # 1. Always log to console for debugging
    print(f"NOTIFICATION TRIGGERED: {message}")

    # 2. If Slack URL exists, send it
    if slack_url:
        try:
            httpx.post(slack_url, json={"text": message})
        except Exception as e:
            logger.error(f"Failed to send Slack alert: {e}")


def analyze_customer_intent(data: EcomWebhook) -> AIIntelligence:
    """Call GPT-4o-mini to classify intent, sentiment, and urgency."""
    prompt = f"""
    Analyze this E-commerce customer message:
    Customer Spend: ${data.lifetime_spend}
    Message: "{data.message}"

    Classify into:
    - Intent: [PURCHASE, REFUND, WISMO, SPAM]
    - Sentiment: [POSITIVE, NEUTRAL, NEGATIVE]
    - Urgency: 1-10 (High spend + Negative sentiment = 10)
    - Summary: Brief one-sentence summary of the customer's need.

    Return JSON only with keys: intent, urgency, sentiment, summary.
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a Senior CX Strategist."},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
        )
        res = json.loads(response.choices[0].message.content)

        # VIP Logic: Spend over $1000 or AI flagged high urgency
        is_vip = data.lifetime_spend > 1000 or res.get("urgency", 0) >= 9

        intel = AIIntelligence(
            intent=res.get("intent", "UNKNOWN"),
            urgency=res.get("urgency", 1),
            sentiment=res.get("sentiment", "NEUTRAL"),
            is_vip=is_vip,
            summary=res.get("summary", "No summary provided."),
        )

        # Trigger notification if VIP or urgent
        if intel.is_vip or intel.urgency >= 9:
            notify_team(intel, data.customer_email)

        return intel

    except Exception as e:
        logger.error(f"AI analysis error: {e}")
        return AIIntelligence(
            intent="ERROR",
            urgency=1,
            sentiment="NEUTRAL",
            is_vip=False,
            summary="Analysis failed.",
        )
