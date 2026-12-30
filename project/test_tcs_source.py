from job_sources.tcs_source import TCSJobSource


source = TCSJobSource()

data = source.fetch_jobs()

print("TCS source retrieved successfully.")
print("Downloaded characters:", len(data))