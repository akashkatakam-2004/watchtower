import base64
import os
import pickle

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from langchain_groq import ChatGroq

load_dotenv()


def get_gmail_service():
    creds = None
    token_b64 = os.getenv("GMAIL_TOKEN_B64")

    if token_b64:
        token_data = base64.b64decode(token_b64.strip())
        creds = pickle.loads(token_data)
        print("Loaded Gmail token from environment.")
    elif os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)
        print("Loaded Gmail token from local file.")

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        print("Gmail token refreshed.")

    if creds is None:
        raise RuntimeError(
            "No Gmail token found. Set GMAIL_TOKEN_B64 in GitHub Secrets "
            "or keep token.pickle locally."
        )

    service = build("gmail", "v1", credentials=creds, cache_discovery=False)
    print("Gmail connected successfully.")
    return service


def get_recent_emails(service, max_results=10):
    results = (
        service.users()
        .messages()
        .list(userId="me", maxResults=max_results, q="is:unread")
        .execute()
    )

    messages = results.get("messages", [])
    emails = []

    for msg in messages:
        txt = service.users().messages().get(userId="me", id=msg["id"]).execute()

        headers = txt["payload"]["headers"]
        subject = next(
            (h["value"] for h in headers if h["name"] == "Subject"), "No Subject"
        )
        sender = next(
            (h["value"] for h in headers if h["name"] == "From"), "Unknown"
        )

        body = ""
        if "parts" in txt["payload"]:
            for part in txt["payload"]["parts"]:
                if part["mimeType"] == "text/plain":
                    data = part["body"].get("data", "")
                    body = base64.urlsafe_b64decode(data).decode(
                        "utf-8", errors="ignore"
                    )
                    break
        elif "body" in txt["payload"]:
            data = txt["payload"]["body"].get("data", "")
            body = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")

        emails.append(
            {
                "id": msg["id"],
                "subject": subject,
                "sender": sender,
                "body": body[:500],
            }
        )

    return emails


def analyze_email(email):
    llm = ChatGroq(
        model="openai/gpt-oss-20b",   # changed from llama-3.1-8b-instant
        api_key=os.getenv("GROQ_API_KEY"),
    )
    prompt = f"""You are an email analyzer for a job seeker named Akash.

Analyze this email and respond in exactly this format:
CATEGORY: [URGENT/ROUTINE/IGNORE]
REASON: [one line reason]
ACTION: [what to do]

Email Subject: {email['subject']}
From: {email['sender']}
Body: {email['body']}

URGENT if: interview invite, recruiter asking for details/skills/resume, job offer, assessment test
ROUTINE if: application received confirmation, newsletter, job alerts
IGNORE if: spam, promotions, unrelated"""

    response = llm.invoke(prompt)
    return response.content


def send_discord_alert(email, analysis):
    from discord_notify import notify

    message = f"""**URGENT EMAIL - Watchtower Alert**

**Subject:** {email['subject']}
**From:** {email['sender']}

**Analysis:**
{analysis}

Check your Gmail immediately."""

    notify(message)
    print(f"Discord alert sent for: {email['subject']}")
