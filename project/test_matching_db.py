from matching import match_student_to_all_jobs


student_id = "24nn1a1206"

results = match_student_to_all_jobs(student_id)

print("=" * 60)
print("MATCHING RESULTS")
print("=" * 60)

print("Total active jobs checked:", len(results))
print()

for job in results[:20]:
    print("-" * 60)
    print("Job ID:", job["job_id"])
    print("Company:", job["company_name"])
    print("Job Title:", job["job_title"])
    print("Role:", job["job_role"])
    print("Minimum CGPA:", job["minimum_cgpa"])
    print("Location:", job["location"])

    print("CGPA Eligible:", job["cgpa_eligible"])
    print("Role Match:", job["role_match"])
    print("Skill Match:", job["skill_match_percentage"])

    print("Matched Skills:", job["matched_skills"])
    print("Missing Skills:", job["missing_skills"])

    print("Status:", job["status"])
    print("Apply URL:", job["apply_url"])

print("=" * 60)

