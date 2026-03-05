import asyncio
import json
import os
from datetime import datetime, UTC
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from postgrest.exceptions import APIError
from supabase import create_client

# Supabase Credentials (Get these from your Supabase Dashboard)
SUPABASE_URL = "https://nlsipnkeobxnekhhfjdk.supabase.co"
SUPABASE_SERVICE_ROLE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5sc2lwbmtlb2J4bmVraGhmamRrIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc3MjY5Njc5MiwiZXhwIjoyMDg4MjcyNzkyfQ.zTw4E4ryZcq5gJv6EsW1CiU-N-7IoOfMYalzWhH4Q-w"
SUPABASE_KEY = SUPABASE_SERVICE_ROLE_KEY or os.getenv(
    "SUPABASE_KEY",
    "",
)
supabase = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_KEY else None


def save_local_backup(data):
    backup_path = "github_profiles_backup.jsonl"
    with open(backup_path, "a", encoding="utf-8") as backup_file:
        backup_file.write(json.dumps({"saved_at": datetime.now(UTC).isoformat(), **data}) + "\n")
    print(f"Saved locally to {backup_path}")


async def get_first_text(page, selectors, default="N/A"):
    for selector in selectors:
        locator = page.locator(selector).first
        try:
            if await locator.count() > 0:
                text = (await locator.inner_text(timeout=5000)).strip()
                if text:
                    return text
        except PlaywrightTimeoutError:
            continue
    return default

async def scrape_github():
    async with async_playwright() as p:
        # 1. Launch Browser
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        try:
            # 2. Go to the URL [cite: 5]
            url = "https://github.com/shantanujain18"
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
            await page.wait_for_selector("main", timeout=30000)

            # 3. Extract Data [cite: 7, 8, 9, 10, 11, 12, 13]
            # We use CSS selectors to find the info on the page
            data = {
                "username": await get_first_text(page, [
                    ".p-nickname",
                    "span[itemprop='additionalName']",
                ]),
                "name": await get_first_text(page, [
                    ".p-name",
                    "span[itemprop='name']",
                ]),
                "bio": await get_first_text(page, [
                    ".p-note",
                    "div.user-profile-bio div",
                ]),
                "followers": await get_first_text(page, [
                    "a[href*='tab=followers'] span.text-bold",
                    "a[href*='tab=followers'] span.Counter",
                    "a[href*='tab=followers'] span",
                ]),
                "following": await get_first_text(page, [
                    "a[href*='tab=following'] span.text-bold",
                    "a[href*='tab=following'] span.Counter",
                    "a[href*='tab=following'] span",
                ]),
                "repo_count": await get_first_text(page, [
                    "a[href*='tab=repositories'] span.Counter",
                    "a[href*='tab=repositories'] span",
                    "a[href$='?tab=repositories'] span",
                ])
            }

            print(f"Extracted: {data}")

            # 4. Store in Supabase [cite: 14]
            if not SUPABASE_SERVICE_ROLE_KEY:
                print("SUPABASE_SERVICE_ROLE_KEY is not set. Skipping Supabase insert.")
                print("Set SUPABASE_SERVICE_ROLE_KEY to insert without RLS errors.")
                save_local_backup(data)
                return

            try:
                supabase.table("github_profiles").insert(data).execute()
                print("Data stored successfully in Supabase!")
            except APIError as insert_error:
                print(f"Supabase insert failed: {insert_error}")
                print("Verify SUPABASE_SERVICE_ROLE_KEY and table name github_profiles.")
                save_local_backup(data)
        except APIError as error:
            print(f"Supabase insert failed: {error}")
            save_local_backup(data)
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_github())