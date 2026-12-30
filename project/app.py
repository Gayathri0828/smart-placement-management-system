
import os
import re

from flask import (
    Flask, render_template, request, redirect,
    session, url_for, flash
)

from database import get_connection
from matching import match_student_to_all_jobs


# =========================================================
# APP CONFIGURATION
# =========================================================

app = Flask(__name__)

app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "smartplacements-local-development-key"
)


# =========================================================
# LOCATION OPTIONS
# =========================================================

LOCATION_OPTIONS = [
    "Andhra Pradesh",
    "Telangana",
    "Karnataka",
    "Tamil Nadu",
    "Kerala",
    "Puducherry",
    "Other India",
    "Remote - India",
    "Remote - Worldwide",
    "United States",
    "Canada",
    "United Kingdom",
    "Europe",
    "Other International"
]


# =========================================================
# SOUTH INDIA LOCATIONS
# =========================================================

SOUTH_INDIA = [
    "andhra pradesh",
    "telangana",
    "karnataka",
    "tamil nadu",
    "kerala",
    "puducherry",
    "pondicherry",

    # Andhra Pradesh
    "vijayawada",
    "visakhapatnam",
    "vizag",
    "tirupati",
    "guntur",
    "nellore",
    "kurnool",
    "rajahmundry",
    "kadapa",
    "anantapur",
    "anantapuram",
    "amaravati",
    "kakinada",
    "ongole",
    "eluru",
    "srikakulam",
    "machilipatnam",
    "tenali",
    "proddatur",

    # Telangana
    "hyderabad",
    "warangal",
    "karimnagar",
    "khammam",
    "nizamabad",
    "mahbubnagar",
    "siddipet",
    "adilabad",
    "suryapet",

    # Karnataka
    "bengaluru",
    "bangalore",
    "mysuru",
    "mysore",
    "mangalore",
    "mangaluru",
    "hubli",
    "hubballi",
    "dharwad",
    "belgaum",
    "belagavi",
    "gulbarga",
    "kalaburagi",
    "tumkur",
    "tumakuru",
    "shivamogga",
    "shimoga",
    "udupi",
    "hassan",
    "davangere",
    "ballari",
    "bellary",

    # Tamil Nadu
    "chennai",
    "coimbatore",
    "madurai",
    "salem",
    "trichy",
    "tiruchirappalli",
    "tiruppur",
    "erode",
    "vellore",
    "tirunelveli",
    "thoothukudi",
    "tuticorin",
    "thanjavur",
    "kanchipuram",
    "hosur",
    "dindigul",
    "karur",
    "nagercoil",

    # Kerala
    "kochi",
    "kozhikode",
    "calicut",
    "thiruvananthapuram",
    "trivandrum",
    "thrissur",
    "kollam",
    "palakkad",
    "alappuzha",
    "kottayam",
    "kannur",
    "kasaragod",
    "malappuram",

    # Puducherry
    "puducherry",
    "pondicherry",
    "karaikal",
    "yanam",
    "mahe"
]


# =========================================================
# OTHER INDIA LOCATIONS
# =========================================================

INDIA_LOCATIONS = [
    "india",
    "indian",
    "mumbai",
    "pune",
    "delhi",
    "new delhi",
    "gurgaon",
    "gurugram",
    "noida",
    "kolkata",
    "jaipur",
    "ahmedabad",
    "chandigarh",
    "lucknow",
    "bhopal",
    "indore",
    "nagpur",
    "surat",
    "vadodara",
    "rajkot",
    "patna",
    "ranchi",
    "jamshedpur",
    "guwahati",
    "bhubaneswar",
    "cuttack",
    "raipur",
    "dehradun",
    "shimla",
    "jammu",
    "srinagar",
    "faridabad",
    "ghaziabad",
    "meerut",
    "amritsar",
    "ludhiana",
    "jalandhar",
    "panipat",
    "sonipat",
    "greater noida",
    "maharashtra",
    "uttar pradesh",
    "madhya pradesh",
    "rajasthan",
    "gujarat",
    "west bengal",
    "bihar",
    "jharkhand",
    "odisha",
    "assam",
    "punjab",
    "haryana",
    "uttarakhand",
    "himachal pradesh"
]


# =========================================================
# INTERNATIONAL LOCATIONS
# =========================================================

INTERNATIONAL_LOCATIONS = [
    # Countries
    "canada",
    "united states",
    "united kingdom",
    "usa",
    "u s a",
    "uk",
    "europe",
    "germany",
    "france",
    "australia",
    "singapore",
    "japan",
    "ireland",
    "netherlands",
    "switzerland",
    "sweden",
    "uae",
    "dubai",
    "israel",
    "mexico",
    "brazil",
    "poland",
    "romania",
    "austria",
    "south korea",
    "taiwan",
    "vietnam",
    "thailand",
    "new zealand",
    "turkey",
    "portugal",
    "spain",
    "italy",
    "luxembourg",
    "saudi arabia",
    "ksa",

    # International cities
    "toronto",
    "vancouver",
    "montreal",
    "new york",
    "new york city",
    "nyc",
    "california",
    "san francisco",
    "south san francisco",
    "sf",
    "seattle",
    "sea",
    "chicago",
    "chi",
    "atlanta",
    "atl",
    "london",
    "dublin",
    "auckland",
    "sydney",
    "melbourne",
    "tokyo",
    "paris",
    "berlin",
    "lisbon",
    "milan",
    "madrid",
    "warsaw",
    "bucharest",
    "sao paulo",
    "hanoi",
    "bangkok",
    "barcelona",
    "taipei",
    "mexico city",
    "cdmx",
    "amsterdam",
    "zurich",
    "geneva",
    "stockholm",
    "copenhagen",
    "oslo",
    "helsinki",
    "brussels",
    "munich",
    "frankfurt",
    "hamburg",
    "rome",
    "vienna",
    "prague",
    "budapest",
    "tel aviv",
    "jerusalem"
]


# =========================================================
# PREFERRED LOCATION ALIASES
# =========================================================

PREFERRED_LOCATION_ALIASES = {

    "andhra pradesh": [
        "andhra pradesh",
        "vijayawada",
        "visakhapatnam",
        "vizag",
        "tirupati",
        "guntur",
        "nellore",
        "kurnool",
        "rajahmundry",
        "kadapa",
        "anantapur",
        "anantapuram",
        "amaravati",
        "kakinada",
        "ongole",
        "eluru",
        "srikakulam",
        "machilipatnam",
        "tenali",
        "proddatur"
    ],

    "telangana": [
        "telangana",
        "hyderabad",
        "warangal",
        "karimnagar",
        "khammam",
        "nizamabad",
        "mahbubnagar",
        "siddipet",
        "adilabad",
        "suryapet"
    ],

    "karnataka": [
        "karnataka",
        "bengaluru",
        "bangalore",
        "mysuru",
        "mysore",
        "mangalore",
        "mangaluru",
        "hubli",
        "hubballi",
        "dharwad",
        "belgaum",
        "belagavi",
        "gulbarga",
        "kalaburagi",
        "tumkur",
        "tumakuru",
        "shivamogga",
        "shimoga",
        "udupi",
        "hassan",
        "davangere",
        "ballari",
        "bellary"
    ],

    "tamil nadu": [
        "tamil nadu",
        "chennai",
        "coimbatore",
        "madurai",
        "salem",
        "trichy",
        "tiruchirappalli",
        "tiruppur",
        "erode",
        "vellore",
        "tirunelveli",
        "thoothukudi",
        "tuticorin",
        "thanjavur",
        "kanchipuram",
        "hosur",
        "dindigul",
        "karur",
        "nagercoil"
    ],

    "kerala": [
        "kerala",
        "kochi",
        "kozhikode",
        "calicut",
        "thiruvananthapuram",
        "trivandrum",
        "thrissur",
        "kollam",
        "palakkad",
        "alappuzha",
        "kottayam",
        "kannur",
        "kasaragod",
        "malappuram"
    ],

    "puducherry": [
        "puducherry",
        "pondicherry",
        "karaikal",
        "yanam",
        "mahe"
    ],

    "united states": [
        "united states",
        "usa",
        "u s a",
        "us",
        "new york",
        "new york city",
        "nyc",
        "san francisco",
        "south san francisco",
        "sf",
        "seattle",
        "sea",
        "chicago",
        "chi",
        "atlanta",
        "atl",
        "austin",
        "california",
        "toronto"
    ],

    "canada": [
        "canada",
        "toronto",
        "vancouver",
        "montreal",
        "ontario"
    ],

    "united kingdom": [
        "united kingdom",
        "uk",
        "london",
        "england"
    ],

    "europe": [
        "europe",
        "germany",
        "france",
        "ireland",
        "dublin",
        "netherlands",
        "switzerland",
        "sweden",
        "poland",
        "romania",
        "austria",
        "portugal",
        "spain",
        "italy",
        "luxembourg"
    ]
}


# =========================================================
# COMMON HELPERS
# =========================================================

def clean_text(value):
    return str(value or "").strip()


def normalize_location(value):
    return clean_text(value).lower()


def canonical_location(value):
    value = normalize_location(value)

    value = re.sub(
        r"[^a-z0-9]+",
        " ",
        value
    )

    return re.sub(
        r"\s+",
        " ",
        value
    ).strip()


def contains_location(text, keywords):

    normalized = canonical_location(text)

    for keyword in keywords:

        keyword = canonical_location(keyword)

        if not keyword:
            continue

        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(keyword)
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, normalized):
            return True

    return False


def safe_percentage(value):

    try:

        if value is None:
            return 0.0

        if isinstance(value, str):

            match = re.search(
                r"-?\d+(?:\.\d+)?",
                value
            )

            if not match:
                return 0.0

            return float(match.group())

        return float(value)

    except (TypeError, ValueError):
        return 0.0


# =========================================================
# LOCATION CLASSIFICATION
# =========================================================

def is_south_india(location):

    return contains_location(
        location,
        SOUTH_INDIA
    )


def is_india_location(location):

    return contains_location(
        location,
        INDIA_LOCATIONS
    )


def is_international_location(location):

    return contains_location(
        location,
        INTERNATIONAL_LOCATIONS
    )


def is_remote_location(location):

    return contains_location(
        location,
        [
            "remote",
            "work from anywhere",
            "worldwide",
            "distributed",
            "global remote",
            "us rem",
            "us remote",
            "remote us",
            "remote in the us",
            "remote north america"
        ]
    )


# =========================================================
# PREFERRED LOCATION MATCHING
# =========================================================

def preferred_location_matches(
    preferred_location,
    job_location
):

    preferred = canonical_location(
        preferred_location
    )

    job = canonical_location(
        job_location
    )

    if not preferred or not job:
        return False

    if preferred == "other india":

        return (
            is_india_location(job_location)
            and not is_south_india(job_location)
            and not is_remote_location(job_location)
        )

    if preferred == "remote india":

        return (
            is_remote_location(job_location)
            and (
                is_india_location(job_location)
                or is_south_india(job_location)
            )
        )

    if preferred == "remote worldwide":

        return (
            is_remote_location(job_location)
            and (
                is_international_location(job_location)
                or contains_location(
                    job_location,
                    [
                        "worldwide",
                        "global",
                        "anywhere"
                    ]
                )
            )
        )

    if preferred in PREFERRED_LOCATION_ALIASES:

        return contains_location(
            job_location,
            PREFERRED_LOCATION_ALIASES[preferred]
        )

    return contains_location(
        job_location,
        [preferred]
    )


# =========================================================
# SINGLE JOB LOCATION PRIORITY
# =========================================================

def get_single_location_priority(location):

    location = clean_text(location)

    if not location:
        return 5

    south = is_south_india(location)
    india = is_india_location(location)
    international = is_international_location(location)
    remote = is_remote_location(location)

    # Priority 1: Any South Indian location.
    # Example: Bangalore, Hyderabad, Chennai,
    # Remote Bangalore, India Bangalore.

    if south:
        return 1

    # Priority 2: Remote India.
    # Check before ordinary India.

    if remote and india:
        return 3

    # Priority 3: Other Indian locations.

    if india:
        return 2

    # Priority 4: International jobs.

    if international:
        return 4

    # Generic remote jobs without a country.

    if remote:
        return 4

    # Priority 5: Unknown locations.

    return 5


# =========================================================
# FINAL JOB LOCATION PRIORITY
# =========================================================

def get_location_priority(
    location,
    preferred_locations=None
):

    location = clean_text(location)

    if not location:
        return 5

    preferred_locations = preferred_locations or []

    # -----------------------------------------------------
    # 1. STUDENT PREFERRED LOCATIONS
    # -----------------------------------------------------

    for preferred in preferred_locations:

        if preferred_location_matches(
            preferred,
            location
        ):
            return 0

    # -----------------------------------------------------
    # 2. BEST AVAILABLE LOCATION
    # -----------------------------------------------------

    # Important:
    # Do not split "Remote, India" into separate
    # unrelated location values.
    #
    # Check the complete location string so that:
    #
    # Remote, Bangalore       -> South India
    # Remote, India           -> Remote India
    # Remote, Canada          -> International
    # Chicago, Bangalore      -> South India
    # Delhi, Mumbai           -> Other India
    # NYC, SF, Chicago        -> International

    return get_single_location_priority(location)


# =========================================================
# LOCATION DISPLAY
# =========================================================

def format_job_location(location):

    location = clean_text(location)

    if not location:
        return "Not specified by employer"

    parts = [
        clean_text(part)
        for part in re.split(r"[;|]", location)
        if clean_text(part)
    ]

    if not parts:
        return "Not specified by employer"

    return " | ".join(
        dict.fromkeys(parts)
    )


# =========================================================
# DATABASE HELPERS
# =========================================================

def get_registration_data():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT SKILL_ID, SKILL_NAME
            FROM SKILLS
            ORDER BY SKILL_NAME
        """)

        skills = cursor.fetchall()

        cursor.execute("""
            SELECT ROLE_ID, ROLE_NAME
            FROM ROLES
            ORDER BY ROLE_NAME
        """)

        roles = cursor.fetchall()

        return skills, roles

    finally:

        cursor.close()
        connection.close()


def get_student_profile(student_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT ID, NAME, EMAIL, DEPARTMENT,
                   CGPA, GRADUATION_YEAR
            FROM STUDENTS
            WHERE ID = :student_id
        """, {
            "student_id": student_id
        })

        row = cursor.fetchone()

        if not row:
            return None, [], [], []

        student = {
            "id": row[0],
            "name": row[1],
            "email": row[2],
            "department": row[3],
            "cgpa": row[4],
            "graduation_year": row[5]
        }

        cursor.execute("""
            SELECT S.SKILL_ID, S.SKILL_NAME
            FROM SKILLS S
            JOIN STUDENT_SKILLS SS
                ON S.SKILL_ID = SS.SKILL_ID
            WHERE SS.STUDENT_ID = :student_id
            ORDER BY S.SKILL_NAME
        """, {
            "student_id": student_id
        })

        skills = cursor.fetchall()

        cursor.execute("""
            SELECT R.ROLE_ID, R.ROLE_NAME
            FROM ROLES R
            JOIN STUDENT_INTERESTED_ROLES SR
                ON R.ROLE_ID = SR.ROLE_ID
            WHERE SR.STUDENT_ID = :student_id
            ORDER BY R.ROLE_NAME
        """, {
            "student_id": student_id
        })

        roles = cursor.fetchall()

        locations = get_student_preferred_locations(
            cursor,
            student_id
        )

        return student, skills, roles, locations

    finally:

        cursor.close()
        connection.close()


# =========================================================
# PREFERRED LOCATION DATABASE HELPERS
# =========================================================

def ensure_location_table(cursor):

    cursor.execute("""
        SELECT COUNT(*)
        FROM USER_TABLES
        WHERE TABLE_NAME = 'STUDENT_PREFERRED_LOCATIONS'
    """)

    exists = cursor.fetchone()[0]

    if not exists:

        cursor.execute("""
            CREATE TABLE STUDENT_PREFERRED_LOCATIONS (
                STUDENT_ID VARCHAR2(20) NOT NULL,
                LOCATION_NAME VARCHAR2(100) NOT NULL
            )
        """)


def get_student_preferred_locations(
    cursor,
    student_id
):

    ensure_location_table(cursor)

    cursor.execute("""
        SELECT LOCATION_NAME
        FROM STUDENT_PREFERRED_LOCATIONS
        WHERE STUDENT_ID = :student_id
        ORDER BY LOCATION_NAME
    """, {
        "student_id": student_id
    })

    return [
        row[0]
        for row in cursor.fetchall()
    ]


def save_student_preferred_locations(
    cursor,
    student_id,
    locations
):

    ensure_location_table(cursor)

    cursor.execute("""
        DELETE FROM STUDENT_PREFERRED_LOCATIONS
        WHERE STUDENT_ID = :student_id
    """, {
        "student_id": student_id
    })

    valid_locations = [
        clean_text(location)
        for location in locations
        if clean_text(location) in LOCATION_OPTIONS
    ]

    for location in dict.fromkeys(valid_locations):

        cursor.execute("""
            INSERT INTO STUDENT_PREFERRED_LOCATIONS
                (STUDENT_ID, LOCATION_NAME)
            VALUES (:student_id, :location)
        """, {
            "student_id": student_id,
            "location": location
        })


# =========================================================
# JOB ORGANIZATION
# =========================================================

def organize_jobs(
    matched_jobs,
    preferred_locations=None
):

    preferred_locations = preferred_locations or []

    groups = {
        "recommended": [],
        "partial": [],
        "review": [],
        "other": [],
        "unavailable": [],
        "no_roles": [],
        "not_eligible": []
    }

    for job in matched_jobs:

        if not isinstance(job, dict):
            continue

        job["location_display"] = format_job_location(
            job.get("location")
        )

        status = clean_text(
            job.get("status")
        ).lower()

        if status == "eligible":

            group = "recommended"

        elif status == "partial match":

            group = "partial"

        elif status == "review required":

            group = "review"

        elif status == "requirements unavailable":

            group = "unavailable"

        elif status == "no selected roles":

            group = "no_roles"

        elif status == "not eligible":

            group = "not_eligible"

        else:

            group = "other"

        groups[group].append(job)

    # -----------------------------------------------------
    # LOCATION-FIRST SORTING
    # -----------------------------------------------------

    def job_sort_key(job):

        location_priority = get_location_priority(
            job.get("location"),
            preferred_locations
        )

        skill_percentage = safe_percentage(
            job.get("skill_match_percentage")
        )

        job_title = clean_text(
            job.get("job_title")
            or job.get("title")
        ).lower()

        return (
            location_priority,
            -skill_percentage,
            job_title
        )

    # Sort every category independently.

    for group_name in groups:

        groups[group_name].sort(
            key=job_sort_key
        )

    # Combined recommended tab.

    groups["recommended_all"] = sorted(
        groups["recommended"] + groups["partial"],
        key=job_sort_key
    )

    # Counts.

    counts = {
        key: len(value)
        for key, value in groups.items()
        if key != "recommended_all"
    }

    return groups, counts


# =========================================================
# HOME
# =========================================================

@app.route("/")
def index():

    if session.get("student_id"):

        return redirect(
            url_for("dashboard")
        )

    return render_template("index.html")


# =========================================================
# REGISTER
# =========================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    skills, roles = get_registration_data()

    if request.method == "POST":

        student_id = clean_text(
            request.form.get("student_id")
            or request.form.get("id")
        )

        name = clean_text(
            request.form.get("name")
        )

        email = clean_text(
            request.form.get("email")
        ).lower()

        department = clean_text(
            request.form.get("department")
        )

        cgpa = clean_text(
            request.form.get("cgpa")
        )

        graduation_year = clean_text(
            request.form.get("graduation_year")
        )

        selected_skills = request.form.getlist("skills")
        selected_roles = request.form.getlist("roles")
        selected_locations = request.form.getlist("locations")

        if not all([
            student_id,
            name,
            email,
            department,
            cgpa
        ]):

            flash(
                "Please fill in all required fields.",
                "error"
            )

            return render_template(
                "register.html",
                skills=skills,
                roles=roles,
                location_options=LOCATION_OPTIONS,
                selected_skills=selected_skills,
                selected_roles=selected_roles,
                selected_locations=selected_locations
            )

        try:

            cgpa_value = float(cgpa)

            graduation_value = (
                int(graduation_year)
                if graduation_year else None
            )

            if not 0 <= cgpa_value <= 10:
                raise ValueError

        except ValueError:

            flash(
                "Enter valid CGPA and graduation year.",
                "error"
            )

            return render_template(
                "register.html",
                skills=skills,
                roles=roles,
                location_options=LOCATION_OPTIONS,
                selected_skills=selected_skills,
                selected_roles=selected_roles,
                selected_locations=selected_locations
            )

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                SELECT COUNT(*)
                FROM STUDENTS
                WHERE UPPER(TRIM(ID)) = :student_id
                   OR UPPER(TRIM(EMAIL)) = :email
            """, {
                "student_id": student_id.upper(),
                "email": email.upper()
            })

            if cursor.fetchone()[0] > 0:

                flash(
                    "Student ID or email is already registered.",
                    "error"
                )

                return render_template(
                    "register.html",
                    skills=skills,
                    roles=roles,
                    location_options=LOCATION_OPTIONS,
                    selected_skills=selected_skills,
                    selected_roles=selected_roles,
                    selected_locations=selected_locations
                )

            cursor.execute("""
                INSERT INTO STUDENTS
                    (ID, NAME, EMAIL, DEPARTMENT,
                     CGPA, GRADUATION_YEAR)
                VALUES
                    (:id, :name, :email, :department,
                     :cgpa, :graduation_year)
            """, {
                "id": student_id,
                "name": name,
                "email": email,
                "department": department,
                "cgpa": cgpa_value,
                "graduation_year": graduation_value
            })

            for skill_id in selected_skills:

                cursor.execute("""
                    INSERT INTO STUDENT_SKILLS
                        (STUDENT_ID, SKILL_ID)
                    VALUES (:student_id, :skill_id)
                """, {
                    "student_id": student_id,
                    "skill_id": int(skill_id)
                })

            for role_id in selected_roles:

                cursor.execute("""
                    INSERT INTO STUDENT_INTERESTED_ROLES
                        (STUDENT_ID, ROLE_ID)
                    VALUES (:student_id, :role_id)
                """, {
                    "student_id": student_id,
                    "role_id": int(role_id)
                })

            save_student_preferred_locations(
                cursor,
                student_id,
                selected_locations
            )

            connection.commit()

            flash(
                "Registration successful. Please log in.",
                "success"
            )

            return redirect(
                url_for("login")
            )

        except Exception:

            connection.rollback()

            app.logger.exception(
                "Registration failed"
            )

            flash(
                "Registration could not be completed. Please check the details.",
                "error"
            )

        finally:

            cursor.close()
            connection.close()

    return render_template(
        "register.html",
        skills=skills,
        roles=roles,
        location_options=LOCATION_OPTIONS,
        selected_skills=[],
        selected_roles=[],
        selected_locations=[]
    )


# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        student_id = clean_text(
            request.form.get("student_id")
            or request.form.get("id")
        )

        email = clean_text(
            request.form.get("email")
        ).lower()

        if not student_id or not email:

            flash(
                "Enter your Student ID and registered email.",
                "error"
            )

            return render_template("login.html")

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                SELECT ID, NAME, EMAIL
                FROM STUDENTS
                WHERE UPPER(TRIM(ID)) = :student_id
                  AND LOWER(TRIM(EMAIL)) = :email
            """, {
                "student_id": student_id.upper(),
                "email": email
            })

            student = cursor.fetchone()

            if student:

                session.clear()

                session["student_id"] = student[0]
                session["student_name"] = student[1]

                return redirect(
                    url_for("dashboard")
                )

            flash(
                "Invalid Student ID or registered email. Please check both details.",
                "error"
            )

        except Exception:

            app.logger.exception(
                "Login failed"
            )

            flash(
                "Unable to verify your login details. Please try again.",
                "error"
            )

        finally:

            cursor.close()
            connection.close()

    return render_template("login.html")


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
def dashboard():

    student_id = session.get("student_id")

    if not student_id:

        return redirect(
            url_for("login")
        )

    student, skills, roles, locations = get_student_profile(
        student_id
    )

    if not student:

        session.clear()

        flash(
            "Student account was not found.",
            "error"
        )

        return redirect(
            url_for("login")
        )

    matched_jobs = match_student_to_all_jobs(
        student_id
    )

    job_groups, job_counts = organize_jobs(
        matched_jobs,
        locations
    )

    student_tuple = (
        student["id"],
        student["name"],
        student["email"],
        student["department"],
        student["cgpa"],
        student["graduation_year"]
    )

    return render_template(
        "dashboard.html",
        student=student_tuple,
        skills=skills,
        roles=roles,
        preferred_locations=locations,
        job_groups=job_groups,
        job_counts=job_counts,
        matched_jobs=matched_jobs
    )


# =========================================================
# PROFILE
# =========================================================

@app.route("/profile")
def profile():

    student_id = session.get("student_id")

    if not student_id:

        return redirect(
            url_for("login")
        )

    student, skills, roles, locations = get_student_profile(
        student_id
    )

    if not student:

        session.clear()

        return redirect(
            url_for("login")
        )

    return render_template(
        "profile.html",
        student=student,
        skills=skills,
        roles=roles,
        preferred_locations=locations
    )


# =========================================================
# EDIT PROFILE
# =========================================================

@app.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():

    student_id = session.get("student_id")

    if not student_id:

        return redirect(
            url_for("login")
        )

    (
        student,
        selected_skills,
        selected_roles,
        selected_locations
    ) = get_student_profile(student_id)

    if not student:

        session.clear()

        return redirect(
            url_for("login")
        )

    all_skills, all_roles = get_registration_data()

    if request.method == "POST":

        name = clean_text(
            request.form.get("name")
        )

        email = clean_text(
            request.form.get("email")
        ).lower()

        department = clean_text(
            request.form.get("department")
        )

        cgpa = clean_text(
            request.form.get("cgpa")
        )

        graduation_year = clean_text(
            request.form.get("graduation_year")
        )

        skills = request.form.getlist("skills")
        roles = request.form.getlist("roles")
        locations = request.form.getlist("locations")

        try:

            cgpa_value = float(cgpa)

            graduation_value = (
                int(graduation_year)
                if graduation_year else None
            )

            if not 0 <= cgpa_value <= 10:
                raise ValueError

        except ValueError:

            flash(
                "Enter a valid CGPA and graduation year.",
                "error"
            )

            return render_template(
                "edit_profile.html",
                student=student,
                skills=all_skills,
                roles=all_roles,
                selected_skills=[
                    str(row[0])
                    for row in selected_skills
                ],
                selected_roles=[
                    str(row[0])
                    for row in selected_roles
                ],
                selected_locations=selected_locations,
                location_options=LOCATION_OPTIONS
            )

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                UPDATE STUDENTS
                SET NAME = :name,
                    EMAIL = :email,
                    DEPARTMENT = :department,
                    CGPA = :cgpa,
                    GRADUATION_YEAR = :graduation_year
                WHERE ID = :student_id
            """, {
                "name": name,
                "email": email,
                "department": department,
                "cgpa": cgpa_value,
                "graduation_year": graduation_value,
                "student_id": student_id
            })

            cursor.execute("""
                DELETE FROM STUDENT_SKILLS
                WHERE STUDENT_ID = :student_id
            """, {
                "student_id": student_id
            })

            for skill_id in skills:

                cursor.execute("""
                    INSERT INTO STUDENT_SKILLS
                        (STUDENT_ID, SKILL_ID)
                    VALUES (:student_id, :skill_id)
                """, {
                    "student_id": student_id,
                    "skill_id": int(skill_id)
                })

            cursor.execute("""
                DELETE FROM STUDENT_INTERESTED_ROLES
                WHERE STUDENT_ID = :student_id
            """, {
                "student_id": student_id
            })

            for role_id in roles:

                cursor.execute("""
                    INSERT INTO STUDENT_INTERESTED_ROLES
                        (STUDENT_ID, ROLE_ID)
                    VALUES (:student_id, :role_id)
                """, {
                    "student_id": student_id,
                    "role_id": int(role_id)
                })

            save_student_preferred_locations(
                cursor,
                student_id,
                locations
            )

            connection.commit()

            session["student_name"] = name

            flash(
                "Profile updated successfully.",
                "success"
            )

            return redirect(
                url_for("profile")
            )

        except Exception:

            connection.rollback()

            app.logger.exception(
                "Profile update failed"
            )

            flash(
                "Unable to update profile. Please try again.",
                "error"
            )

        finally:

            cursor.close()
            connection.close()

    return render_template(
        "edit_profile.html",
        student=student,
        skills=all_skills,
        roles=all_roles,
        selected_skills=[
            str(row[0])
            for row in selected_skills
        ],
        selected_roles=[
            str(row[0])
            for row in selected_roles
        ],
        selected_locations=selected_locations,
        location_options=LOCATION_OPTIONS
    )


# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("login")
    )


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(debug=True)
