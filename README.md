# Job Autopilot

A Python automation system built to solve a real job-search problem: searching many remote job boards by hand, filtering out senior roles, and preparing a tailored application for each match.

## What it does
1. Fetches jobs from free APIs and RSS feeds (Remotive, RemoteOK, Arbeitnow, Jobicy, We Work Remotely, Jobspresso, Hacker News, Adzuna).
2. Filters out senior titles and roles requiring 7+ years.
3. Scores each job 0-100 against a target skill profile, using Gemini when a key is configured and a keyword fallback otherwise.
4. Logs matches to `jobs.csv` and emails a digest.
5. Optionally builds an ATS-safe DOCX CV from a profile file and emails an application with it attached.

Auto-apply is **off by default** (`AUTO_APPLY=false`). Early versions matched roles that were too senior and produced inaccurate content, so a manual safety switch and stricter filtering were added. Automation should be reviewed before it acts on your behalf.

## Project structure
- `main.py` - pipeline orchestration
- `job_sources.py` - one fetcher per job source
- `scoring.py` - filtering, keyword scoring, optional AI scoring
- `cv_builder.py` - ATS-safe CV generation with python-docx
- `email_sender.py` - Gmail sending with retry and SSL fallback
- `config.py` - configuration and environment variables
- `profile.example.json` - template candidate profile

## Setup
```bash
pip install -r requirements.txt
cp profile.example.json profile.json   # then edit with your own details
cp .env.example .env                   # fill in your own keys locally
python main.py
```
Secrets are read from environment variables only. In GitHub Actions they come from repository secrets; see `.github/workflows/jobs.yml`.

## What I learned
Structuring a multi-file Python project, integrating third-party APIs with fallbacks, managing secrets securely, debugging a scheduled workflow from logs, and building validation and a manual stop into automation instead of only the happy path.
