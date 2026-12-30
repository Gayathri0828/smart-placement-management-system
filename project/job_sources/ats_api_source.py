import requests
from datetime import datetime

from .base_source import JobSource


class ATSApiSource(JobSource):

    source_type = "ATS_API"

    def fetch_jobs(self, source_config):
        source_url = source_config["source_url"]

        response = requests.get(
            source_url,
            params={"content": "true"},
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        return data.get("jobs", [])

    def normalize_job(self, raw_job, source_config):

        return {
            "external_job_id": str(raw_job.get("id")),
            "company_id": source_config["company_id"],
            "job_title": raw_job.get("title"),
            "location": self.get_location(raw_job),
            "description": raw_job.get("content"),
            "experience_required": None,
            "source_url": source_config["source_url"],
            "apply_url": raw_job.get("absolute_url"),
            "posted_date": self.get_posted_date(raw_job),
            "status": "ACTIVE",
            "source_id": source_config["source_id"]
        }

    def get_location(self, raw_job):

        location = raw_job.get("location")

        if isinstance(location, dict):
            return location.get("name")

        return None

    def get_posted_date(self, raw_job):

        value = raw_job.get("first_published")

        if not value:
            return None

        try:
            return datetime.fromisoformat(
                value.replace("Z", "+00:00")
            ).replace(tzinfo=None)

        except ValueError:
            return None