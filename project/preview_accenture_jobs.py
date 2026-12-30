
import requests
import json

API_URL = (
    "https://accenture.wd103.myworkdayjobs.com"
    "/wday/cxs/accenture/AccentureCareers/jobs"
)

HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0"
}

PAYLOAD = {
    "appliedFacets": {},
    "limit": 20,
    "offset": 0,
    "searchText": ""
}


def main():
    print("=" * 65)
    print("ACCENTURE OFFICIAL JOB FEED - READ ONLY PREVIEW")
    print("=" * 65)

    try:
        response = requests.post(
            API_URL,
            headers=HEADERS,
            json=PAYLOAD,
            timeout=30
        )

        print("HTTP STATUS:", response.status_code)
        response.raise_for_status()

        data = response.json()

        print("TOTAL REPORTED JOBS:", data.get("total", "Unknown"))

        jobs = data.get("jobPostings", [])

        print("JOBS RECEIVED:", len(jobs))
        print("\nJOB LISTINGS")
        print("-" * 65)

        for index, job in enumerate(jobs, start=1):
            title = job.get("title", "Not specified")
            location = job.get("locationsText", "Not specified")
            external_path = job.get("externalPath", "")

            apply_url = (
                "https://accenture.wd103.myworkdayjobs.com"
                "/AccentureCareers"
                + external_path
            ) if external_path else "Not available"

            print(f"\n{index}. {title}")
            print("Location:", location)
            print("Posted:", job.get("postedOn", "Not specified"))
            print("Apply:", apply_url)

        print("\n" + "=" * 65)
        print("AVAILABLE LOCATION / COUNTRY FILTERS")
        print("=" * 65)

        for facet in data.get("facets", []):
            print("\nFILTER:", facet.get("facetParameter"))

            for option in facet.get("values", facet.get("facets", [])):
                print(json.dumps(option, ensure_ascii=False))

        if not jobs:
            print("\nNo job postings returned. Check the response above.")

    except requests.RequestException as error:
        print("\nFEED REQUEST FAILED:", error)

    except ValueError as error:
        print("\nINVALID JSON RESPONSE:", error)


if __name__ == "__main__":
    main()
