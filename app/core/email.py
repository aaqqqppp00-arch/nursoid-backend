import httpx
from typing import Dict, Any

import os

BREVO_API_KEY = os.getenv("BREVO_API_KEY", "")
BREVO_URL = "https://api.brevo.com/v3/smtp/email"

async def send_email(to_email: str, subject: str, html_content: str) -> bool:
    headers = {
        "accept": "application/json",
        "api-key": BREVO_API_KEY,
        "content-type": "application/json"
    }
    
    payload = {
        "sender": {"name": "DEPI SMS Admin", "email": "admin@depi.edu"},
        "to": [{"email": to_email}],
        "subject": subject,
        "htmlContent": html_content
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(BREVO_URL, headers=headers, json=payload)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
