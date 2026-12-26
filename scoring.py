"""Filtering and scoring jobs against the target profile."""
import re, json, requests
from config import CONFIG, GEMINI_API_KEY

def is_banned(title, description):
    t=title.lower(); d=description.lower()[:4000]
    if any(b in t for b in CONFIG["banned_title_words"]): return True,"Banned senior title"
    if any(b in d for b in CONFIG["banned_desc_words"]): return True,"Requires 7+ years"
    return False,""

def keyword_score(title, description):
    text=(title+" "+description).lower()
    titles=sum(1 for x in CONFIG["titles"] if x.lower() in text)
    skills=sum(1 for x in CONFIG["skills"] if x.lower() in text)
    boost=sum(1 for b in CONFIG["boost_words"] if b in text)
    score=min(95,30+titles*12+skills*4+boost*6)
    if any(loc in text for loc in CONFIG["locations_wanted"]): score+=5
    return min(100,score)

def gemini_score(title, company, description):
    """Optional AI scoring with a keyword fallback when no key is configured."""
    if not GEMINI_API_KEY: return keyword_score(title,description),"Keyword fallback"
    prompt=(f"Score 0-100 for a candidate with skills: {', '.join(CONFIG['skills'])}. "
            f"Reject senior roles. Job: {title} at {company}. Description: {description[:3000]}. "
            'Return only JSON: {"score": 0, "reason": "one sentence"}')
    for model in ["gemini-2.5-flash","gemini-2.0-flash"]:
        try:
            url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
            r=requests.post(url,json={"contents":[{"parts":[{"text":prompt}]}]},timeout=25)
            text=r.json()["candidates"][0]["content"]["parts"][0]["text"]
            data=json.loads(re.sub(r"```json|```","",text).strip())
            return int(data["score"]),data.get("reason","")
        except Exception:
            continue
    return keyword_score(title,description),"Gemini fallback"

def extract_email(text):
    m=re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",text or "")
    return m.group(0) if m else ""
