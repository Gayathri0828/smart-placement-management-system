
from database import get_connection


# =========================================================
# 1. RELATED ROLE CONFIGURATION
# =========================================================

RELATED_ROLE_RULES = {
    "python developer": {
        "related_roles": [
            "backend developer",
            "software developer"
        ],
        "evidence_skills": ["python"],
        "title_keywords": ["python"]
    }
}


# =========================================================
# 2. NORMALIZATION
# =========================================================

def normalize_text(value):

    if value is None:
        return ""

    return " ".join(str(value).strip().casefold().split())


# =========================================================
# 3. CGPA ELIGIBILITY
# =========================================================

def check_cgpa_eligibility(student_cgpa, minimum_cgpa):

    if student_cgpa is None or minimum_cgpa is None:
        return None

    return float(student_cgpa) >= float(minimum_cgpa)


# =========================================================
# 4. ROLE MATCHING
# =========================================================

def get_role_match_type(
    student_roles,
    job_role,
    job_title=None,
    job_skills=None
):

    if not job_role:
        return None

    normalized_job_role = normalize_text(job_role)

    normalized_student_roles = {
        normalize_text(role)
        for role in (student_roles or [])
        if role
    }

    if not normalized_student_roles:
        return "No Match"

    # Exact role match

    if normalized_job_role in normalized_student_roles:
        return "Exact Match"

    normalized_title = normalize_text(job_title)

    normalized_job_skills = {
        normalize_text(skill)
        for skill in (job_skills or [])
        if skill
    }

    other_language_keywords = [
        "(ruby)",
        "(java)",
        "(javascript)",
        "(typescript)",
        "(golang)",
        "(go)",
        "(c++)",
        "(c#)",
        "(php)",
        "(rust)",
        "(scala)"
    ]

    for student_role in normalized_student_roles:

        rules = RELATED_ROLE_RULES.get(student_role)

        if not rules:
            continue

        if normalized_job_role not in rules["related_roles"]:
            continue

        # Exclude other programming language specializations

        if any(
            keyword in normalized_title
            for keyword in other_language_keywords
        ):
            continue

        title_evidence = any(
            keyword in normalized_title
            for keyword in rules["title_keywords"]
        )

        skill_evidence = any(
            skill in normalized_job_skills
            for skill in rules["evidence_skills"]
        )

        if normalized_job_role == "backend developer":

            if title_evidence or skill_evidence:
                return "Related Match"

        elif normalized_job_role == "software developer":

            if title_evidence:
                return "Related Match"

    return "No Match"


def check_role_match(
    student_roles,
    job_role,
    job_title=None,
    job_skills=None
):

    match_type = get_role_match_type(
        student_roles,
        job_role,
        job_title,
        job_skills
    )

    if match_type is None:
        return None

    return match_type in [
        "Exact Match",
        "Related Match"
    ]


# =========================================================
# 5. REQUIRED SKILL MATCHING
# =========================================================

def calculate_skill_match(student_skills, job_skills):

    if not job_skills:

        return {
            "match_percentage": None,
            "matched_skills": [],
            "missing_skills": []
        }

    student_skill_map = {
        normalize_text(skill): skill
        for skill in (student_skills or [])
        if skill
    }

    matched_skills = []
    missing_skills = []

    for skill in job_skills:

        normalized_skill = normalize_text(skill)

        if normalized_skill in student_skill_map:
            matched_skills.append(skill)

        else:
            missing_skills.append(skill)

    percentage = (
        len(matched_skills) / len(job_skills)
    ) * 100

    return {
        "match_percentage": round(percentage, 2),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }


# =========================================================
# 6. MATCH STATUS
# =========================================================

def determine_match_status(
    cgpa_eligible,
    role_match,
    skill_match_percentage,
    student_roles
):

    # No selected roles

    if not student_roles:
        return "No Selected Roles"

    # Known academic disqualification

    if cgpa_eligible is False:
        return "Not Eligible"

    # Job role is not classified

    if role_match is None:
        return "Requirements Unavailable"

    # Job does not align with selected roles

    if role_match is False:
        return "Other Opportunity"

    # Academic or skill information is incomplete

    if cgpa_eligible is None:
        return "Review Required"

    if skill_match_percentage is None:
        return "Review Required"

    # All known requirements are satisfied

    if skill_match_percentage == 100:
        return "Eligible"

    # Some required skills are available

    if skill_match_percentage > 0:
        return "Partial Match"

    # No required skills matched

    return "Review Required"


# =========================================================
# 7. MATCH ONE STUDENT WITH ONE JOB
# =========================================================

def match_student_to_job(
    student_cgpa,
    student_roles,
    student_skills,
    minimum_cgpa,
    job_role,
    job_skills,
    job_title=None
):

    cgpa_eligible = check_cgpa_eligibility(
        student_cgpa,
        minimum_cgpa
    )

    role_match_type = get_role_match_type(
        student_roles=student_roles,
        job_role=job_role,
        job_title=job_title,
        job_skills=job_skills
    )

    role_match = (
        None
        if role_match_type is None
        else role_match_type in [
            "Exact Match",
            "Related Match"
        ]
    )

    skill_result = calculate_skill_match(
        student_skills,
        job_skills
    )

    status = determine_match_status(
        cgpa_eligible=cgpa_eligible,
        role_match=role_match,
        skill_match_percentage=skill_result["match_percentage"],
        student_roles=student_roles
    )

    return {
        "cgpa_eligible": cgpa_eligible,
        "role_match": role_match,
        "role_match_type": role_match_type,
        "skill_match_percentage": skill_result["match_percentage"],
        "matched_skills": skill_result["matched_skills"],
        "missing_skills": skill_result["missing_skills"],
        "status": status
    }


# =========================================================
# 8. GET CURRENT STUDENT INFORMATION
# =========================================================

def get_student_data(student_id, connection):

    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                ID,
                NAME,
                CGPA
            FROM STUDENTS
            WHERE ID = :student_id
            """,
            {"student_id": student_id}
        )

        student_row = cursor.fetchone()

        if not student_row:
            return None

        # Fetch this student's current skills

        cursor.execute(
            """
            SELECT DISTINCT
                S.SKILL_NAME
            FROM STUDENT_SKILLS SS
            JOIN SKILLS S
                ON S.SKILL_ID = SS.SKILL_ID
            WHERE SS.STUDENT_ID = :student_id
            ORDER BY S.SKILL_NAME
            """,
            {"student_id": student_id}
        )

        student_skills = [
            row[0]
            for row in cursor.fetchall()
        ]

        # Fetch this student's current interested roles

        cursor.execute(
            """
            SELECT DISTINCT
                R.ROLE_NAME
            FROM STUDENT_INTERESTED_ROLES SIR
            JOIN ROLES R
                ON R.ROLE_ID = SIR.ROLE_ID
            WHERE SIR.STUDENT_ID = :student_id
            ORDER BY R.ROLE_NAME
            """,
            {"student_id": student_id}
        )

        student_roles = [
            row[0]
            for row in cursor.fetchall()
        ]

        return {
            "id": student_row[0],
            "name": student_row[1],
            "cgpa": student_row[2],
            "skills": student_skills,
            "roles": student_roles
        }

    finally:
        cursor.close()


# =========================================================
# 9. GET ACTIVE JOBS
# =========================================================

def get_active_jobs(connection):

    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                J.JOB_ID,
                J.JOB_TITLE,
                J.MINIMUM_CGPA,
                R.ROLE_NAME,
                J.COMPANY_ID,
                C.COMPANY_NAME,
                J.LOCATION,
                J.APPLY_URL
            FROM JOBS J
            LEFT JOIN ROLES R
                ON R.ROLE_ID = J.ROLE_ID
            LEFT JOIN COMPANIES C
                ON C.COMPANY_ID = J.COMPANY_ID
            WHERE UPPER(TRIM(J.STATUS)) = 'ACTIVE'
            ORDER BY J.JOB_ID
            """
        )

        return cursor.fetchall()

    finally:
        cursor.close()


# =========================================================
# 10. GET ALL REQUIRED JOB SKILLS
# =========================================================

def get_all_job_skills(connection):

    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                JS.JOB_ID,
                S.SKILL_NAME
            FROM JOB_SKILLS JS
            JOIN SKILLS S
                ON S.SKILL_ID = JS.SKILL_ID
            ORDER BY
                JS.JOB_ID,
                S.SKILL_NAME
            """
        )

        job_skills = {}

        for job_id, skill_name in cursor.fetchall():

            if job_id not in job_skills:
                job_skills[job_id] = []

            job_skills[job_id].append(skill_name)

        return job_skills

    finally:
        cursor.close()


# =========================================================
# 11. MATCH CURRENT STUDENT WITH ALL ACTIVE JOBS
# =========================================================

def match_student_to_all_jobs(student_id):

    connection = get_connection()

    try:

        # Always fetch the current student from Oracle.

        student = get_student_data(
            student_id,
            connection
        )

        if student is None:
            return []

        # Fetch the active jobs

        jobs = get_active_jobs(connection)

        # Fetch job skills once, not once per job

        all_job_skills = get_all_job_skills(
            connection
        )

        results = []

        for job in jobs:

            (
                job_id,
                job_title,
                minimum_cgpa,
                job_role,
                company_id,
                company_name,
                location,
                apply_url
            ) = job

            required_skills = all_job_skills.get(
                job_id,
                []
            )

            match_result = match_student_to_job(
                student_cgpa=student["cgpa"],
                student_roles=student["roles"],
                student_skills=student["skills"],
                minimum_cgpa=minimum_cgpa,
                job_role=job_role,
                job_skills=required_skills,
                job_title=job_title
            )

            results.append({

                "student_id": student["id"],

                "job_id": job_id,
                "job_title": job_title,
                "company_id": company_id,
                "company_name": company_name,
                "location": location,
                "apply_url": apply_url,
                "job_role": job_role,
                "minimum_cgpa": minimum_cgpa,
                "job_skills": required_skills,

                **match_result

            })

        return results

    finally:
        connection.close()
