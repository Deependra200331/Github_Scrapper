# GitHub Profile Scraper (Playwright + Supabase)

This project scrapes profile data from a GitHub user page and tries to store it in Supabase.
If database insert fails (or credentials are missing), it saves the scraped data to a local JSONL backup file.

## How to run

1. Open PowerShell in this project folder:
   - `cd C:\Users\deependra\OneDrive\Desktop\azeris`

2. Activate virtual environment:
   - `.\.venv\Scripts\Activate.ps1`

3. Install dependencies:
   - `python -m pip install -r requirements.txt`

4. Install Playwright Chromium (first time only):
   - `python -m playwright install chromium`

5. (Recommended) Set Supabase service role key for DB inserts:
   - `$env:SUPABASE_SERVICE_ROLE_KEY="<your_service_role_key>"`

6. Run scraper:
   - `python main.py`

### Expected output
- Always prints extracted GitHub profile fields.
- If Supabase insert works: prints success message.
- If insert fails: prints error and writes a local backup line to `github_profiles_backup.jsonl`.

## Assumptions made

- The target profile URL is fixed in code (`https://github.com/shantanujain18`).
- The Supabase table exists as `github_profiles` and accepts these columns:
  - `username`, `name`, `bio`, `followers`, `following`, `repo_count`
- Playwright selectors may change as GitHub UI evolves; fallback selectors cover common layouts.
- Script runs as a server-side automation task, so service role usage is acceptable in local/dev runs.
- If Supabase fails, local JSONL backup is an acceptable temporary persistence mechanism.

## Improvements with more time

- Move secrets and URL config to `.env` and validate at startup.
- Parameterize GitHub username via CLI arg instead of hardcoding.
- Add structured logging and retries with exponential backoff.
- Add unit/integration tests (selector extraction + Supabase insert mock).
- Add schema validation and type normalization (e.g., convert counters to integers).
- Add dedup/upsert logic in Supabase to avoid duplicate profile rows.
- Add Dockerfile and CI workflow for reproducible execution.
