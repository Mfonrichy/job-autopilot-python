"""Gmail sending with retry and an SSL fallback."""
import os, time, smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from config import GMAIL_USER, GMAIL_APP_PASSWORD

def build_message(to, subject, body, attach_path=None):
    msg=MIMEMultipart(); msg["From"]=GMAIL_USER; msg["To"]=to; msg["Subject"]=subject
    msg.attach(MIMEText(body,"plain"))
    if attach_path and os.path.exists(attach_path):
        with open(attach_path,"rb") as f:
            part=MIMEApplication(f.read(),Name=os.path.basename(attach_path))
        part["Content-Disposition"]=f'attachment; filename="{os.path.basename(attach_path)}"'
        msg.attach(part)
    return msg

def send_email(to, subject, body, attach_path=None):
    if not GMAIL_USER or not GMAIL_APP_PASSWORD:
        print(f"[SKIP EMAIL] Gmail secrets not configured: {subject}"); return False
    for attempt in range(1,4):
        try:
            with smtplib.SMTP("smtp.gmail.com",587,timeout=60) as s:
                s.ehlo(); s.starttls(); s.ehlo()
                s.login(GMAIL_USER,GMAIL_APP_PASSWORD)
                s.send_message(build_message(to,subject,body,attach_path))
            print(f"Email sent: {subject}"); return True
        except Exception as e:
            print(f"Email attempt {attempt} failed: {e}")
            if attempt<3: time.sleep(5)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com",465,timeout=60) as s:
            s.login(GMAIL_USER,GMAIL_APP_PASSWORD)
            s.send_message(build_message(to,subject,body,attach_path))
        return True
    except Exception as e:
        print(f"Email failed after retries: {e}"); return False

def build_application_email(profile, title, company):
    name=profile.get("name","")
    return (f"Dear Hiring Team,\n\nI am applying for the {title} role at {company}. "
            f"{profile.get('summary_base','')}\n\nMy CV is attached for your review. "
            f"Thank you for your consideration.\n\nKind regards,\n{name}\n{profile.get('contact','')}")
