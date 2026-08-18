import base64
import json
import os
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import streamlit as st
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CREDENTIALS_FILE = os.path.join(SCRIPT_DIR, "credentials.json")
TOKEN_FILE = os.path.join(SCRIPT_DIR, "token.json")
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


def _get_token_data():
    try:
        if "gmail_token" in st.secrets:
            raw = st.secrets["gmail_token"]
            return json.loads(raw) if isinstance(raw, str) else dict(raw)
    except Exception:
        pass
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, encoding="utf-8") as f:
            return json.load(f)
    return None


def _persist_token_if_possible(creds):
    try:
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(creds.to_json())
    except OSError:
        pass


def get_gmail_service():
    token_data = _get_token_data()
    creds = Credentials.from_authorized_user_info(token_data, SCOPES) if token_data else None

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        elif os.path.exists(CREDENTIALS_FILE):
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        else:
            raise RuntimeError(
                "Connexion Gmail impossible : ajoute le contenu de token.json dans les "
                "secrets Streamlit sous la clé 'gmail_token'."
            )
        _persist_token_if_possible(creds)

    return build("gmail", "v1", credentials=creds)


def create_invoice_draft(service, to_email, subject, body_text, pdf_path):
    message = MIMEMultipart()
    message["to"] = to_email
    message["subject"] = subject
    message.attach(MIMEText(body_text))

    with open(pdf_path, "rb") as f:
        attachment = MIMEApplication(f.read(), _subtype="pdf")
    attachment.add_header(
        "Content-Disposition", "attachment", filename=os.path.basename(pdf_path)
    )
    message.attach(attachment)

    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service.users().drafts().create(userId="me", body={"message": {"raw": raw}}).execute()
