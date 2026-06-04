import os
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

def generate_reply(email, profile):
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=os.getenv("GROQ_API_KEY")
    )
    
    prompt = f"""You are Akash Katakam, a final-year ECE student and AI/ML engineer.
Write a professional, concise email reply to this recruiter.

Recruiter Email:
Subject: {email['subject']}
From: {email['sender']}
Body: {email['body']}

Your Profile:
{profile}

Rules:
- Be professional and confident
- Keep it under 150 words
- Mention you are attaching your resume
- Express enthusiasm for the role
- Sign off as Akash Katakam

Write only the email body, no subject line."""

    response = llm.invoke(prompt)
    return response.content

def send_reply_with_resume(service, original_email, reply_body, sender_email):
    message = MIMEMultipart()
    message['to'] = sender_email
    message['subject'] = f"Re: {original_email['subject']}"
    
    # Add body
    message.attach(MIMEText(reply_body, 'plain'))
    
    # Attach resume
    resume_path = 'resume.pdf'
    if os.path.exists(resume_path):
        with open(resume_path, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                'attachment; filename="Akash_Katakam_Resume.pdf"'
            )
            message.attach(part)
        print("✅ Resume attached")
    
    # Send
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service.users().messages().send(
        userId='me',
        body={'raw': raw}
    ).execute()
    
    print(f"✅ Reply sent to: {sender_email}")
    return reply_body

def needs_reply(analysis, email_body):
    keywords = [
        'share your resume', 'send your resume', 'your cv',
        'your skills', 'your experience', 'tell us about yourself',
        'your background', 'your portfolio', 'your details',
        'attach your resume', 'please share', 'kindly share'
    ]
    body_lower = email_body.lower()
    analysis_lower = analysis.lower()
    
    return any(keyword in body_lower or keyword in analysis_lower 
               for keyword in keywords)