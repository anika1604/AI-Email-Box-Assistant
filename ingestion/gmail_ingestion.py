import os
import pickle
import base64
from bs4 import BeautifulSoup
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import email.utils

# If modifying these scopes, delete the file token.pickle.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
MAX_BODY_LENGTH = 5000

def get_gmail_service():
    """Shows basic usage of the Gmail API.
    Lists the user's Gmail labels.
    """
    creds = None
    # NOTE: The file token.pickle stores the user's access and refresh tokens locally.
    # This is acceptable for a local hackathon prototype, but it is NOT a production-safe
    # pattern. In production, tokens should be encrypted and stored in a secure database/vault.
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)

    service = build('gmail', 'v1', credentials=creds)
    return service

def decode_base64_data(data):
    if not data:
        return ""
    padding = '=' * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding).decode("utf-8", errors="replace")

def extract_best_body(payload):
    """
    Recursively search email payload for text/plain.
    If no text/plain is found, fall back to text/html.
    """
    found_html = ""
    
    mime_type = payload.get('mimeType')
    body = payload.get('body', {})
    data = body.get('data')

    if mime_type == 'text/plain' and data:
        return decode_base64_data(data)
    elif mime_type == 'text/html' and data:
        decoded_html = decode_base64_data(data)
        soup = BeautifulSoup(decoded_html, 'html.parser')
        return soup.get_text(separator='\n')
        
    if 'parts' in payload:
        for part in payload['parts']:
            part_body = extract_best_body(part)
            if part_body:
                part_mime = part.get('mimeType')
                if part_mime == 'text/plain':
                    return part_body
                elif part_mime == 'text/html':
                    if not found_html:
                        found_html = part_body
                else:
                    return part_body
                        
    return found_html

def get_recent_threads(max_threads=20):
    service = get_gmail_service()
    
    # Call the Gmail API to list threads
    results = service.users().threads().list(userId='me', labelIds=['INBOX'], maxResults=max_threads).execute()
    threads_data = results.get('threads', [])

    normalized_threads = []
    
    for t_data in threads_data:
        thread_id = t_data['id']
        thread_detail = service.users().threads().get(userId='me', id=thread_id).execute()
        
        subject = "No Subject"
        participants_set = set()
        messages_list = []
        
        for msg in thread_detail.get('messages', []):
            headers = msg['payload'].get('headers', [])
            
            msg_from = ""
            msg_date = ""
            
            for header in headers:
                name = header['name'].lower()
                value = header['value']
                
                if name == 'subject' and subject == "No Subject":
                    subject = value
                elif name in ('from', 'to', 'cc'):
                    # Parse addresses safely
                    parsed_addresses = email.utils.getaddresses([value])
                    for real_name, email_addr in parsed_addresses:
                        if email_addr:
                            # We only want the bare email address
                            clean_addr = email_addr.strip().lower()
                            participants_set.add(clean_addr)
                            if name == 'from' and not msg_from:
                                msg_from = clean_addr
                elif name == 'date':
                    # Format to ISO 8601
                    try:
                        parsed_date = email.utils.parsedate_to_datetime(value)
                        msg_date = parsed_date.isoformat()
                    except Exception:
                        msg_date = value # fallback
            
            # Extract body
            body_text = extract_best_body(msg['payload'])
            
            messages_list.append({
                "from": msg_from,
                "date": msg_date,
                "body": body_text.strip()[:MAX_BODY_LENGTH]
            })
            
        normalized_threads.append({
            "thread_id": thread_id,
            "subject": subject,
            "participants": list(participants_set),
            "messages": messages_list,
            "summary": None,
            "importance": None,
            "importance_reason": None,
            "tasks": [],
            "draft_reply": None
        })

    return normalized_threads
