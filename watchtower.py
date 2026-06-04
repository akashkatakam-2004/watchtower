from dotenv import load_dotenv

from auto_reply import generate_reply, needs_reply, send_reply_with_resume
from discord_notify import notify
from email_agent import (
    analyze_email,
    get_gmail_service,
    get_recent_emails,
    send_discord_alert,
)
from resume_data import AKASH_PROFILE

load_dotenv()


def scan_emails():
    print("\n" + "=" * 50)
    print("Watchtower scanning emails...")
    print("=" * 50)

    service = get_gmail_service()
    emails = get_recent_emails(service, max_results=10)

    if not emails:
        print("No unread emails found.")
        return

    urgent_count = 0
    routine_count = 0
    replied_count = 0

    for email in emails:
        print(f"\nSubject: {email['subject']}")
        print(f"From: {email['sender']}")

        analysis = analyze_email(email)
        print(f"Analysis: {analysis}")

        if "CATEGORY: URGENT" in analysis:
            urgent_count += 1

            if needs_reply(analysis, email["body"]):
                print("Recruiter asked for details; sending auto reply with resume.")
                reply = generate_reply(email, AKASH_PROFILE)
                sender_email = email["sender"].split("<")[-1].replace(">", "").strip()
                send_reply_with_resume(service, email, reply, sender_email)
                replied_count += 1

                notify(
                    "Auto-replied with resume to:\n"
                    f"{email['sender']}\n\n"
                    f"Subject: {email['subject']}"
                )
            else:
                send_discord_alert(email, analysis)
        else:
            routine_count += 1

        print("-" * 40)

    summary = f"""**Watchtower Scan Complete**

Urgent: {urgent_count}
Auto-replied: {replied_count}
Routine: {routine_count}
Total scanned: {len(emails)}"""

    notify(summary)
    print("\nSummary sent to Discord")


if __name__ == "__main__":
    print("Watchtower started for one scheduled scan.")
    scan_emails()
