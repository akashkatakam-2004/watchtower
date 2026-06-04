import os
import pickle
import base64
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send'
]

def get_gmail_service():
    creds = None
    
    # Check for a deployment token first, then the local token file.
    token_b64 = os.getenv("GMAIL_TOKEN_B64")
    
    if token_b64:
        # Running in GitHub Actions or another hosted environment.
        token_data = base64.b64decode(token_b64)
        creds = pickle.loads(token_data)
        print("✅ Loaded Gmail token from environment variable")
    elif os.path.exists('token.pickle'):
        # Running locally - load from file
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
        print("✅ Loaded Gmail token from file")
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            print("✅ Gmail token refreshed")
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    service = build('gmail', 'v1', credentials=creds)
    print("✅ Gmail connected successfully!")
    return service

if __name__ == '__main__':
    service = get_gmail_service()
