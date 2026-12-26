"""Configuration loaded from environment variables. No secrets in code."""
import os, json
from pathlib import Path

GMAIL_USER=os.getenv("GMAIL_USER","")
GMAIL_APP_PASSWORD=os.getenv("GMAIL_APP_PASSWORD","")
NOTIFY_EMAIL=os.getenv("NOTIFY_EMAIL",GMAIL_USER)
GEMINI_API_KEY=os.getenv("GEMINI_API_KEY","")
ADZUNA_APP_ID=os.getenv("ADZUNA_APP_ID","")
ADZUNA_APP_KEY=os.getenv("ADZUNA_APP_KEY","")
AUTO_APPLY=os.getenv("AUTO_APPLY","false").lower()=="true"  # safety switch, off by default
SEEN_FILE="seen_jobs.json"; CSV_FILE="jobs.csv"

CONFIG={
 "titles":["AI Engineer","Junior AI Engineer","AI Automation Engineer","Junior Software Developer","AI Intern","Machine Learning Intern","Automation Specialist","Operations Coordinator","Project Coordinator","Data Analyst","Junior Data Analyst"],
 "skills":["Python","AI Automation","Machine Learning","n8n","Excel","Power BI","Documentation","Scheduling"],
 "banned_title_words":["senior","lead","principal","staff engineer","head of","director","chief","architect","manager"],
 "banned_desc_words":["8+ years","10+ years","7+ years"],
 "boost_words":["junior","entry","intern","graduate","associate","0-2 years","remote"],
 "locations_wanted":["remote","worldwide","anywhere","global"],
 "min_score":50,"auto_apply_score":75,"max_jobs_per_run":120,
}

def load_profile(path="profile.json"):
    """Load the candidate profile. Copy profile.example.json to profile.json locally."""
    p=Path(path)
    if not p.exists(): p=Path("profile.example.json")
    return json.loads(p.read_text())
