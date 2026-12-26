"""Job Autopilot: search, score, log, and optionally apply.

Auto-apply is OFF by default. Set AUTO_APPLY=true only after reviewing
the digest output and confirming the matches and generated documents
are accurate. This manual stop was added after early versions matched
roles that were too senior.
"""
import csv, json, os, time
from config import CONFIG, SEEN_FILE, CSV_FILE, AUTO_APPLY, NOTIFY_EMAIL, load_profile
from job_sources import ALL_SOURCES
from scoring import is_banned, gemini_score, extract_email
from cv_builder import build_cv
from email_sender import send_email, build_application_email

def load_seen():
    if os.path.exists(SEEN_FILE):
        try: return set(json.load(open(SEEN_FILE)))
        except Exception: return set()
    return set()

def save_seen(seen):
    json.dump(sorted(seen),open(SEEN_FILE,"w"))

def main():
    profile=load_profile(); seen=load_seen(); jobs=[]
    for fetch in ALL_SOURCES:
        jobs.extend(fetch()); time.sleep(1)
    print(f"Fetched {len(jobs)} jobs from {len(ALL_SOURCES)} sources")
    new_file=not os.path.exists(CSV_FILE)
    digest=[]
    with open(CSV_FILE,"a",newline="",encoding="utf-8") as f:
        writer=csv.writer(f)
        if new_file: writer.writerow(["score","title","company","location","url","source","reason"])
        for job in jobs[:CONFIG["max_jobs_per_run"]]:
            key=job["url"] or job["title"]+job["company"]
            if key in seen: continue
            seen.add(key)
            banned,_=is_banned(job["title"],job["description"])
            if banned: continue
            score,reason=gemini_score(job["title"],job["company"],job["description"])
            if score<CONFIG["min_score"]: continue
            writer.writerow([score,job["title"],job["company"],job["location"],job["url"],job["source"],reason])
            digest.append(f"{score} | {job['title']} at {job['company']} | {job['url']}")
            apply_email=extract_email(job["description"])
            if AUTO_APPLY and score>=CONFIG["auto_apply_score"] and apply_email:
                cv_path,_=build_cv(profile,job["title"],job["company"],job["description"])
                body=build_application_email(profile,job["title"],job["company"])
                send_email(apply_email,f"Application: {job['title']}",body,cv_path)
    save_seen(seen)
    if NOTIFY_EMAIL and digest:
        send_email(NOTIFY_EMAIL,"Job Autopilot digest","\n".join(digest))
    print(f"Kept {len(digest)} matching jobs. AUTO_APPLY={AUTO_APPLY}")

if __name__=="__main__":
    main()
