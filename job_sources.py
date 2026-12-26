"""Fetchers for free remote-job APIs and RSS feeds.
Each returns dicts with title, company, location, url, description, source.
"""
import re, time, requests
import xml.etree.ElementTree as ET
from config import ADZUNA_APP_ID, ADZUNA_APP_KEY

def fetch_remotive():
    jobs=[]
    try:
        for cat in ["","customer-support","operations","hr","data","software-dev"]:
            url=f"https://remotive.com/api/remote-jobs?limit=40&category={cat}" if cat else "https://remotive.com/api/remote-jobs?limit=50"
            r=requests.get(url,timeout=20)
            for j in r.json().get("jobs",[]): jobs.append({"title":j.get("title",""),"company":j.get("company_name",""),"location":j.get("candidate_required_location","Remote"),"url":j.get("url",""),"description":re.sub("<[^>]+>"," ",j.get("description","")),"source":"Remotive-"+(cat or "all")})
            time.sleep(0.5)
    except Exception as e: print("Remotive fail",e)
    return jobs
def fetch_remoteok():
    jobs=[]
    try:
        r=requests.get("https://remoteok.com/api",headers={"User-Agent":"JobAutopilot"},timeout=20)
        for j in r.json()[1:80]:
            if not isinstance(j,dict): continue
            jobs.append({"title":j.get("position",""),"company":j.get("company",""),"location":"Remote","url":j.get("url",""),"description":re.sub("<[^>]+>"," ",j.get("description","")),"source":"RemoteOK"})
    except Exception as e: print("RemoteOK fail",e)
    return jobs
def fetch_arbeitnow():
    jobs=[]
    try:
        r=requests.get("https://www.arbeitnow.com/api/job-board-api",timeout=20)
        for j in r.json().get("data",[])[:60]: jobs.append({"title":j.get("title",""),"company":j.get("company_name",""),"location":j.get("location","Remote"),"url":j.get("url",""),"description":j.get("description",""),"source":"Arbeitnow"})
    except Exception as e: print("Arbeitnow fail",e)
    return jobs
def fetch_jobicy():
    jobs=[]
    try:
        r=requests.get("https://jobicy.com/api/v2/remote-jobs?count=60",timeout=20)
        for j in r.json().get("jobs",[]): jobs.append({"title":j.get("jobTitle",""),"company":j.get("companyName",""),"location":j.get("jobGeo","Remote"),"url":j.get("url",""),"description":re.sub("<[^>]+>"," ",j.get("jobDescription","")),"source":"Jobicy"})
    except Exception as e: print("Jobicy fail",e)
    return jobs
def fetch_rss(url,source):
    jobs=[]
    try:
        r=requests.get(url,headers={"User-Agent":"JobAutopilot"},timeout=20); root=ET.fromstring(r.content)
        for item in root.findall(".//item")[:50]:
            title=(item.findtext("title") or ""); link=(item.findtext("link") or ""); desc=re.sub("<[^>]+>"," ",item.findtext("description") or ""); company=""
            if " at " in title:
                parts=title.split(" at "); title=parts[0]; company=parts[-1]
            jobs.append({"title":title,"company":company,"location":"Remote","url":link,"description":desc,"source":source})
    except Exception as e: print(f"{source} RSS fail",e)
    return jobs
def fetch_weworkremotely(): return fetch_rss("https://weworkremotely.com/categories/remote-customer-support-jobs.rss","WeWorkRemotely-Support")+fetch_rss("https://weworkremotely.com/categories/remote-programming-jobs.rss","WeWorkRemotely-Dev")+fetch_rss("https://weworkremotely.com/categories/remote-all-other-remote-jobs.rss","WeWorkRemotely-Other")
def fetch_jobspresso(): return fetch_rss("https://jobspresso.co/feed/","Jobspresso")
def fetch_hackernews():
    jobs=[]
    try:
        r=requests.get("https://hn.algolia.com/api/v1/search?query=remote&tags=job&hitsPerPage=50",timeout=20)
        for h in r.json().get("hits",[]): jobs.append({"title":h.get("title",""),"company":"HN Startup","location":"Remote","url":f"https://news.ycombinator.com/item?id={h.get('objectID','')}","description":h.get("title",""),"source":"HackerNews"})
    except Exception as e: print("HN fail",e)
    return jobs
def fetch_adzuna():
    jobs=[]
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY: return jobs
    try:
        for country in ["ng","gb","us"]:
            for q in ["assistant","operations assistant","customer support","AI","admin"]:
                url=f"https://api.adzuna.com/v1/api/jobs/{country}/search/1?app_id={ADZUNA_APP_ID}&app_key={ADZUNA_APP_KEY}&results_per_page=20&what={q}&where=remote"
                r=requests.get(url,timeout=20)
                for j in r.json().get("results",[]): jobs.append({"title":j.get("title",""),"company":j.get("company",{}).get("display_name",""),"location":j.get("location",{}).get("display_name",""),"url":j.get("redirect_url",""),"description":j.get("description",""),"source":f"Adzuna-{country}"})
                time.sleep(0.5)
    except Exception as e: print("Adzuna fail",e)
    return jobs

ALL_SOURCES=[fetch_remotive,fetch_remoteok,fetch_arbeitnow,fetch_jobicy,fetch_weworkremotely,fetch_jobspresso,fetch_hackernews,fetch_adzuna]
