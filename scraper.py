import requests
import csv
import json
import time
from bs4 import BeautifulSoup

URL = "https://remoteok.com/api"

HEADERS = {
    "User-Agent": "JobListingsScraper/1.0"
}

def fetch_jobs():
    for attempt in range(3):
        try:
            response = requests.get(
                URL,
                headers=HEADERS,
                timeout=15
            )

            response.raise_for_status()
            time.sleep(1)

            data = response.json()

            jobs = [
                job for job in data
                if isinstance(job, dict) and job.get("position")
            ]

            print(f"Successfully collected {len(jobs)} jobs.")
            return jobs

        except requests.RequestException as error:
            print(f"Attempt {attempt + 1} failed: {error}")
            time.sleep(2)

    print("Unable to collect jobs.")
    return []

def extract_jobs(raw_jobs):
    jobs = []

    for job in raw_jobs:
        title = job.get("position", "")
        company = job.get("company", "")
        link = job.get("url", "")
        tags = job.get("tags", [])

        if title and company:
            jobs.append({
                "title": title,
                "company": company,
                "link": link,
                "tags": ", ".join(tags)
            })

    return jobs

def save_csv(jobs):
    with open("output/jobs.csv", "w", newline="", encoding="utf-8") as file:
        fieldnames = ["title", "company", "link", "tags"]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(jobs)

    print("Jobs saved to output/jobs.csv")

def save_json(jobs):
    with open("output/jobs.json", "w", encoding="utf-8") as file:
        json.dump(jobs, file, indent=4)

    print("Jobs saved to output/jobs.json")


def generate_report(jobs):
    total_jobs = len(jobs)

    companies = set(
        job["company"] for job in jobs
    )

    jobs_with_tags = sum(
        1 for job in jobs if job["tags"]
    )

    with open("reports/summary.txt", "w", encoding="utf-8") as file:
        file.write("JOB LISTINGS SUMMARY\n")
        file.write("--------------------\n")
        file.write(f"Total jobs collected: {total_jobs}\n")
        file.write(f"Different companies: {len(companies)}\n")
        file.write(f"Jobs with skills/tags: {jobs_with_tags}\n")

    print("Summary report generated.")


def main():
    print("Starting Job Listings Scraper...")

    raw_jobs = fetch_jobs()
    jobs = extract_jobs(raw_jobs)

    save_csv(jobs)
    save_json(jobs)
    generate_report(jobs)

    print("Scraping completed!")


if __name__ == "__main__":
    main()
    