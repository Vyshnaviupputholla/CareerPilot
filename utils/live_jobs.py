
import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()


def search_live_jobs(role, location="India", limit=10):

    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")

    if not app_id or not app_key:
        return pd.DataFrame(), "Adzuna API credentials are missing."

    url = "https://api.adzuna.com/v1/api/jobs/in/search/1"

    params = {
        "app_id": app_id,
        "app_key": app_key,
        "what": role,
        "where": location,
        "results_per_page": limit,
        "max_days_old": 30
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        jobs = []

        for job in data.get("results", []):

            description = job.get("description", "")
            adzuna_link = job.get("redirect_url", "")

            jobs.append({
                "title": job.get("title", "Not specified"),
                "company": job.get("company", {}).get(
                    "display_name", "Not specified"
                ),
                "location": job.get("location", {}).get(
                    "display_name", location
                ),
                "description": description,
                "skills": description,
                "experience": "Check job description",

                # Keep Adzuna link as a temporary fallback
                "apply_link": adzuna_link,

                "posted_date": job.get("created", ""),
                "match_score": 0.0
            })

        print("Total Adzuna jobs received:", len(jobs))

        return pd.DataFrame(jobs), None

    except requests.exceptions.RequestException as error:
        return pd.DataFrame(), f"Adzuna API error: {error}"

    except ValueError:
        return pd.DataFrame(), "Invalid response received from Adzuna."
