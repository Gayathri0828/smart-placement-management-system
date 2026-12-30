
import re
import html
import logging
from datetime import datetime, date

from database import get_connection
from source_registry import SourceRegistry


# ============================================================
# LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


class JobUpdater:

    # ========================================================
    # INITIALIZATION
    # ========================================================

    def __init__(self):

        self.registry = SourceRegistry()

        self.management_patterns = [
            r"\bmanager\b",
            r"\bhead of\b",
            r"\bdirector\b",
            r"\bvice president\b",
            r"\bvp\b",
            r"\bchief\b"
        ]

        # ----------------------------------------------------
        # ROLE MAPPING
        # ----------------------------------------------------

        self.role_patterns = {

            "Machine Learning Engineer": [
                r"\bmachine learning engineer\b",
                r"\bml engineer\b",
                r"\bmlops engineer\b"
            ],

            "Data Scientist": [
                r"\bdata scientist\b",
                r"\bapplied scientist\b",
                r"\bresearch scientist\b"
            ],

            "Data Engineer": [
                r"\bdata engineer\b",
                r"\banalytics engineer\b",
                r"\bbig data engineer\b"
            ],

            "Data Analyst": [
                r"\bdata analyst\b",
                r"\bbusiness intelligence analyst\b",
                r"\bbi analyst\b",
                r"\banalytics analyst\b"
            ],

            "AI Engineer": [
                r"\bartificial intelligence engineer\b",
                r"\bai engineer\b",
                r"\bgenai engineer\b",
                r"\bgenerative ai engineer\b"
            ],

            "Cloud Engineer": [
                r"\bcloud engineer\b",
                r"\bcloud infrastructure engineer\b",
                r"\bcloud operations engineer\b"
            ],

            "Solutions Architect": [
                r"\bsolutions architect\b",
                r"\bsolution architect\b",
                r"\bcloud architect\b",
                r"\benterprise architect\b",
                r"\btechnical architect\b"
            ],

            "Site Reliability Engineer": [
                r"\bsite reliability engineer\b",
                r"\bsre\b",
                r"\breliability engineer\b"
            ],

            "DevOps Engineer": [
                r"\bdevops engineer\b",
                r"\bdevops\b",
                r"\bplatform engineer\b",
                r"\binfrastructure automation engineer\b"
            ],

            "Security Engineer": [
                r"\bsecurity engineer\b",
                r"\bcybersecurity engineer\b",
                r"\binformation security engineer\b",
                r"\bapplication security engineer\b",
                r"\bproduct security engineer\b",
                r"\bsecurity analyst\b",
                r"\bdetection and mitigation engineer\b",
                r"\bdetection mitigation engineer\b"
            ],

            "Network Engineer": [
                r"\bnetwork engineer\b",
                r"\bnetwork administrator\b",
                r"\bnetwork operations engineer\b"
            ],

            "Systems Engineer": [
                r"\bsystems engineer\b",
                r"\bsystem engineer\b",
                r"\bsystems administrator\b",
                r"\bsystem administrator\b",
                r"\btechnical support engineer\b",
                r"\bit support engineer\b",
                r"\bproduction support engineer\b",
                r"\bdata center infrastructure management\b",
                r"\bdcim administrator\b"
            ],

            "Mobile Developer": [
                r"\bmobile developer\b",
                r"\bmobile application developer\b",
                r"\bandroid developer\b",
                r"\bios developer\b",
                r"\bflutter developer\b",
                r"\breact native developer\b"
            ],

            "QA Engineer": [
                r"\bqa engineer\b",
                r"\bquality assurance engineer\b",
                r"\btest automation engineer\b",
                r"\bsoftware test engineer\b",
                r"\bautomation tester\b"
            ],

            "Frontend Developer": [
                r"\bfrontend developer\b",
                r"\bfront end developer\b",
                r"\bui developer\b",
                r"\buser interface developer\b",
                r"\bweb ui developer\b"
            ],

            "Backend Developer": [
                r"\bbackend developer\b",
                r"\bback end developer\b",
                r"\bbackend engineer\b",
                r"\bback end engineer\b",
                r"\bapi developer\b"
            ],

            "Full Stack Developer": [
                r"\bfull stack developer\b",
                r"\bfull-stack developer\b",
                r"\bfullstack developer\b",
                r"\bfull stack engineer\b",
                r"\bfull-stack engineer\b",
                r"\bfullstack engineer\b"
            ],

            "Python Developer": [
                r"\bpython developer\b",
                r"\bpython software engineer\b"
            ],

            "Web Developer": [
                r"\bweb developer\b",
                r"\bweb application developer\b"
            ],

            "Software Developer": [
                r"\bsoftware developer\b",
                r"\bsoftware engineer\b",
                r"\bsoftware engineering intern\b",
                r"\bsoftware engineering internship\b",
                r"\bsoftware engineering\b",
                r"\bapplication developer\b",
                r"\bproduct engineer\b",
                r"\bstaff engineer\b",
                r"\bforward deployed engineer\b",
                r"\bdeveloper relations engineer\b",
                r"\bdeveloper advocate\b",
                r"\benterprise systems developer\b"
            ]
        }

        # ----------------------------------------------------
        # SKILL MATCHING PATTERNS
        # ----------------------------------------------------

        self.skill_patterns = {

            "Python": [r"\bpython\b"],

            "SQL": [
                r"\bsql\b",
                r"\bstructured query language\b"
            ],

            "Java": [r"\bjava\b"],

            "HTML": [
                r"\bhtml5?\b",
                r"\bhypertext markup language\b"
            ],

            "CSS": [
                r"\bcss3?\b",
                r"\bcascading style sheets?\b"
            ],

            "Flask": [r"\bflask\b"],

            "Git": [
                r"\bgit\b",
                r"\bgithub\b",
                r"\bgitlab\b",
                r"\bversion control\b"
            ],

            "JavaScript": [
                r"\bjavascript\b",
                r"\becmascript\b"
            ],

            "C": [
                r"\bC\s+(?:programming|language|developer|development|coding)\b",
                r"\b(?:programming|coding)\s+in\s+C\b",
                r"\b(?:proficient|experienced|skilled)\s+in\s+C\b",
                r"\bembedded\s+C\b",
                r"\bANSI\s+C\b",
                r"\bC(?:89|90|99|11|17|23)\b"
            ],

            "C++": [
                r"(?<![a-z0-9])c\+\+(?![a-z0-9])"
            ],

            "C#": [
                r"(?<![a-z0-9])c#(?![a-z0-9])",
                r"\bc sharp\b"
            ],

            "PHP": [r"\bphp\b"],

            "Django": [r"\bdjango\b"],

            "React": [
                r"\breact\b",
                r"\breact\.js\b",
                r"\breactjs\b"
            ],

            "Angular": [
                r"\bangular\b",
                r"\bangularjs\b"
            ],

            "Node.js": [
                r"\bnode\.?js\b",
                r"\bnodejs\b"
            ],

            "Spring Boot": [
                r"\bspring boot\b",
                r"\bspring framework\b"
            ],

            "Oracle": [
                r"\boracle database\b",
                r"\boracle sql\b",
                r"\boracle db\b"
            ],

            "MySQL": [r"\bmysql\b"],

            "PostgreSQL": [
                r"\bpostgresql\b",
                r"\bpostgres\b"
            ],

            "MongoDB": [
                r"\bmongodb\b",
                r"\bmongo db\b"
            ],

            "AWS": [
                r"\baws\b",
                r"\bamazon web services\b"
            ],

            "Azure": [
                r"\bazure\b",
                r"\bmicrosoft azure\b"
            ],

            "Google Cloud": [
                r"\bgoogle cloud\b",
                r"\bgcp\b",
                r"\bgoogle cloud platform\b"
            ],

            "Docker": [
                r"\bdocker\b",
                r"\bcontainerization\b"
            ],

            "Kubernetes": [
                r"\bkubernetes\b",
                r"\bk8s\b"
            ],

            "Linux": [
                r"\blinux\b",
                r"\bubuntu\b",
                r"\bred hat\b"
            ],

            "Machine Learning": [
                r"\bmachine learning\b",
                r"\bml algorithms\b"
            ],

            "Deep Learning": [r"\bdeep learning\b"],

            "TensorFlow": [r"\btensorflow\b"],

            "PyTorch": [r"\bpytorch\b"],

            "Pandas": [r"\bpandas\b"],

            "NumPy": [r"\bnumpy\b"],

            "REST API": [
                r"\brest api\b",
                r"\brestful api\b",
                r"\brestful services\b"
            ],

            "Nlyte": [r"\bnlyte\b"],

            "Data Center Infrastructure Management": [
                r"\bdata center infrastructure management\b",
                r"\bdata centre infrastructure management\b",
                r"\bdcim\b"
            ],

            "Asset Management": [
                r"\basset management\b",
                r"\basset lifecycle\b"
            ],

            "Infrastructure Operations": [
                r"\binfrastructure operations\b"
            ],

            "Threat Intelligence": [
                r"\bthreat intelligence\b"
            ],

            "Cybersecurity": [
                r"\bcybersecurity\b",
                r"\bcyber security\b"
            ],

            "Network Traffic Analysis": [
                r"\bnetwork traffic analysis\b",
                r"\bnetwork traffic monitoring\b"
            ],

            "Data Analysis": [
                r"\bdata analysis\b",
                r"\bdata analytics\b"
            ],

            "NetSuite": [r"\bnetsuite\b"],

            "Zuora RevPro": [r"\bzuora\s+revpro\b"],

            "Oracle Fusion": [r"\boracle fusion\b"],

            "SuiteScript": [r"\bsuitescript\b"],

            "API Integration": [
                r"\bapi integration\b",
                r"\bapi integrations\b",
                r"\bapi-based integration\b"
            ],

            "Role-Based Access Control": [
                r"\brole[- ]based access control\b",
                r"\brbac\b"
            ],

            "Automation": [
                r"\bautomation\b",
                r"\bautomated workflows?\b"
            ]
        }

        # ----------------------------------------------------
        # SECTION HEADINGS
        # ----------------------------------------------------

        # Only these sections can contribute to required skills.
        self.required_headings = [
            "minimum qualifications",
            "basic qualifications",
            "required qualifications",
            "required skills",
            "must have",
            "what you'll need",
            "what you will need",
            "what we're looking for",
            "what we are looking for",
            "what you bring",
            "requirements",
            "qualifications"
        ]

        # These sections contribute only to preferred skills.
        self.preferred_headings = [
            "preferred qualifications",
            "preferred skills",
            "desired qualifications",
            "desired skills",
            "nice to have",
            "nice-to-have",
            "bonus points",
            "additional qualifications",
            "preferred experience"
        ]

        # These headings stop the previous section from continuing.
        self.other_headings = [
            "responsibilities",
            "key responsibilities",
            "what you'll do",
            "what you will do",
            "about the role",
            "about us",
            "about the company",
            "who we are",
            "our company",
            "benefits",
            "perks",
            "compensation",
            "equal opportunity",
            "about you",
            "your role"
        ]

        all_headings = (
            self.required_headings
            + self.preferred_headings
            + self.other_headings
        )

        # Longer headings are checked first to avoid partial matches.
        all_headings = sorted(
            set(all_headings),
            key=len,
            reverse=True
        )

        self.heading_pattern = re.compile(
            r"(?<![a-z0-9])(?:"
            + "|".join(
                re.escape(item)
                for item in all_headings
            )
            + r")(?![a-z0-9])\s*:?",
            flags=re.IGNORECASE
        )

    # ========================================================
    # TEXT CLEANING
    # ========================================================

    def clean_text(self, value):

        if value is None:
            return ""

        if hasattr(value, "read"):
            value = value.read()

        value = str(value)
        value = html.unescape(value)

        value = re.sub(
            r"<script\b[^>]*>.*?</script>",
            " ",
            value,
            flags=re.IGNORECASE | re.DOTALL
        )

        value = re.sub(
            r"<style\b[^>]*>.*?</style>",
            " ",
            value,
            flags=re.IGNORECASE | re.DOTALL
        )

        value = re.sub(r"<[^>]+>", " ", value)
        value = re.sub(r"\s+", " ", value)

        return value.strip()

    def clean_description(self, description):
        return self.clean_text(description)

    # ========================================================
    # SECTION EXTRACTION
    # ========================================================

    def get_description_sections(self, description):
        """
        Split description into recognized sections.

        Unlabelled opening/company introduction is ignored.
        Responsibilities and company information are not
        automatically treated as mandatory qualifications.
        """

        text = self.clean_description(description)

        if not text:
            return {
                "required": [],
                "preferred": []
            }

        matches = list(
            self.heading_pattern.finditer(text)
        )

        sections = {
            "required": [],
            "preferred": []
        }

        if not matches:
            return sections

        for index, match in enumerate(matches):

            heading = match.group(0).strip().lower()
            start = match.end()

            if index + 1 < len(matches):
                end = matches[index + 1].start()
            else:
                end = len(text)

            section_text = text[start:end].strip()

            if not section_text:
                continue

            if heading in self.preferred_headings:

                sections["preferred"].append(
                    section_text
                )

            elif heading in self.required_headings:

                sections["required"].append(
                    section_text
                )

        return sections

    def get_skill_evidence_text(self, description):
        """
        Compatibility helper.

        Returns only explicit required-qualification sections.
        """

        sections = self.get_description_sections(
            description
        )

        return " ".join(sections["required"]).casefold()

    # ========================================================
    # ROLE METHODS
    # ========================================================

    def get_available_roles(self, cursor):

        cursor.execute("""
            SELECT ROLE_ID, ROLE_NAME
            FROM ROLES
            ORDER BY ROLE_ID
        """)

        rows = cursor.fetchall()

        return {
            str(role_name).strip().lower(): role_id
            for role_id, role_name in rows
            if role_name
        }

    def is_management_role(self, title):

        title = (title or "").lower()

        return any(
            re.search(pattern, title)
            for pattern in self.management_patterns
        )

    def map_job_role(
        self,
        job_title,
        available_roles,
        description=None
    ):

        if not job_title:
            return None

        title = re.sub(
            r"[^a-z0-9+#. ]",
            " ",
            str(job_title).lower()
        )

        title = re.sub(r"\s+", " ", title).strip()

        if self.is_management_role(title):
            return None

        description_text = self.clean_description(
            description
        ).lower()

        # Technical Solutions Engineer
        if re.search(
            r"\btechnical solutions engineer\b",
            title
        ):

            software_signals = [
                r"\bprogramming\b",
                r"\bdebug(?:ging)? integrations?\b",
                r"\bdevelopers?\b",
                r"\bapis?\b",
                r"\bsource code\b",
                r"\bsoftware integrations?\b"
            ]

            evidence_count = sum(
                bool(re.search(pattern, description_text))
                for pattern in software_signals
            )

            role_id = available_roles.get(
                "software developer"
            )

            if evidence_count >= 3 and role_id is not None:
                return role_id

        # Data Center Engineer
        if re.search(
            r"\bdata cent(?:er|re) engineer\b",
            title
        ):

            infrastructure_signals = [
                r"\bnetwork infrastructure\b",
                r"\bservers?\b",
                r"\bdatacent(?:er|re)\b",
                r"\bnetwork deployment\b",
                r"\bglobal infrastructure\b",
                r"\blinux\b"
            ]

            evidence_count = sum(
                bool(re.search(pattern, description_text))
                for pattern in infrastructure_signals
            )

            role_id = available_roles.get(
                "systems engineer"
            )

            if evidence_count >= 2 and role_id is not None:
                return role_id

        # Security Governance Engineer
        if re.search(
            r"\bsecurity governance engineer\b",
            title
        ):

            security_signals = [
                r"\bsecurity policies\b",
                r"\bsecurity standards\b",
                r"\bsecurity compliance\b",
                r"\bsecurity risk\b",
                r"\bsecurity assurance\b",
                r"\bsecurity governance\b"
            ]

            evidence_count = sum(
                bool(re.search(pattern, description_text))
                for pattern in security_signals
            )

            role_id = available_roles.get(
                "security engineer"
            )

            if evidence_count >= 3 and role_id is not None:
                return role_id

        # Design Engineer
        if re.search(r"\bdesign engineer\b", title):

            frontend_evidence = [
                r"\bweb presence\b",
                r"\bstripe\.com\b",
                r"\bin[- ]browser performance\b",
                r"\bweb platform\b",
                r"\bweb animations?\b",
                r"\bdesign systems?\b",
                r"\bfront[- ]end\b",
                r"\bfrontend\b",
                r"\bweb experiences?\b",
                r"\buser interface\b"
            ]

            evidence_count = sum(
                bool(re.search(pattern, description_text))
                for pattern in frontend_evidence
            )

            role_id = available_roles.get(
                "frontend developer"
            )

            if evidence_count >= 2 and role_id is not None:
                return role_id

        # Core Infrastructure Staff Engineer
        if (
            re.search(r"\bstaff engineer\b", title)
            and re.search(r"\bcore infrastructure\b", title)
        ):

            infrastructure_signals = [
                r"\bdatabases?\b",
                r"\bhigh availability\b",
                r"\bdisaster recovery\b",
                r"\baws\b",
                r"\blinux\b",
                r"\bcontainer orchestration\b",
                r"\bnetwork infrastructure\b",
                r"\bdistributed systems?\b"
            ]

            if any(
                re.search(pattern, description_text)
                for pattern in infrastructure_signals
            ):

                role_id = available_roles.get(
                    "systems engineer"
                )

                if role_id is not None:
                    return role_id

        # Full Stack Engineer
        if re.search(
            r"\bfull[\s-]*stack\s+engineer\b|\bfullstack\s+engineer\b",
            title
        ):

            role_id = available_roles.get(
                "full stack developer"
            )

            if role_id is not None:
                return role_id

        # Standard title-based mapping
        for role_name, patterns in self.role_patterns.items():

            role_id = available_roles.get(
                role_name.lower()
            )

            if role_id is None:
                continue

            for pattern in patterns:

                if re.search(pattern, title):
                    return role_id

        return None

    # ========================================================
    # JOB DATABASE METHODS
    # ========================================================

    def get_existing_job_id(
        self,
        cursor,
        source_id,
        external_job_id
    ):

        if external_job_id is None:
            return None

        cursor.execute("""
            SELECT JOB_ID
            FROM JOBS
            WHERE SOURCE_ID = :source_id
              AND EXTERNAL_JOB_ID = :external_job_id
        """, {
            "source_id": source_id,
            "external_job_id": str(external_job_id)
        })

        row = cursor.fetchone()

        return row[0] if row else None

    def parse_posted_date(self, value):

        if not value:
            return None

        if isinstance(value, datetime):
            return value.date()

        if isinstance(value, date):
            return value

        if isinstance(value, (int, float)):

            try:
                return datetime.fromtimestamp(value).date()

            except (ValueError, OverflowError, OSError):
                return None

        value = str(value).strip()

        formats = [
            "%Y-%m-%d",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M:%S.%f",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%SZ"
        ]

        for date_format in formats:

            try:
                return datetime.strptime(
                    value[:26],
                    date_format
                ).date()

            except ValueError:
                continue

        try:
            return datetime.fromisoformat(
                value.replace("Z", "+00:00")
            ).date()

        except ValueError:
            return None

    def save_job(self, cursor, job, role_id):

        source_id = job.get("source_id")
        external_job_id = job.get("external_job_id")

        if source_id is None:
            logger.warning(
                "Skipping job without SOURCE_ID: %s",
                job.get("job_title")
            )
            return None, "SKIPPED"

        if external_job_id is None:
            logger.warning(
                "Skipping job without external ID: %s",
                job.get("job_title")
            )
            return None, "SKIPPED"

        job_title = self.clean_text(
            job.get("job_title")
        )

        if not job_title:
            return None, "SKIPPED"

        description = self.clean_description(
            job.get("description")
        )

        posted_date = self.parse_posted_date(
            job.get("posted_date")
        )

        existing_job_id = self.get_existing_job_id(
            cursor,
            source_id,
            external_job_id
        )

        values = {
            "company_id": job.get("company_id"),
            "role_id": role_id,
            "job_title": job_title[:200],
            "minimum_cgpa": job.get("minimum_cgpa"),
            "location": self.clean_text(
                job.get("location")
            )[:200],
            "experience_required": self.clean_text(
                job.get("experience_required")
            )[:200],
            "source_url": job.get("source_url"),
            "apply_url": job.get("apply_url"),
            "posted_date": posted_date,
            "status": (
                job.get("status") or "ACTIVE"
            )[:20],
            "source_id": source_id,
            "external_job_id": str(external_job_id)[:100],
            "description": description
        }

        if existing_job_id is not None:

            cursor.execute("""
                UPDATE JOBS
                SET
                    COMPANY_ID = :company_id,
                    ROLE_ID = :role_id,
                    JOB_TITLE = :job_title,
                    MINIMUM_CGPA = :minimum_cgpa,
                    LOCATION = :location,
                    EXPERIENCE_REQUIRED = :experience_required,
                    SOURCE_URL = :source_url,
                    APPLY_URL = :apply_url,
                    POSTED_DATE = :posted_date,
                    STATUS = :status,
                    DESCRIPTION = :description,
                    LAST_CHECKED = SYSDATE,
                    UPDATED_AT = SYSDATE
                WHERE JOB_ID = :job_id
            """, {
                **values,
                "job_id": existing_job_id
            })

            return existing_job_id, "UPDATED"

        cursor.execute("""
            SELECT NVL(MAX(JOB_ID), 0) + 1
            FROM JOBS
        """)

        new_job_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO JOBS (
                JOB_ID,
                COMPANY_ID,
                ROLE_ID,
                JOB_TITLE,
                MINIMUM_CGPA,
                LOCATION,
                EXPERIENCE_REQUIRED,
                SOURCE_URL,
                APPLY_URL,
                POSTED_DATE,
                LAST_CHECKED,
                STATUS,
                SOURCE_ID,
                EXTERNAL_JOB_ID,
                FIRST_SEEN,
                UPDATED_AT,
                DESCRIPTION
            )
            VALUES (
                :job_id,
                :company_id,
                :role_id,
                :job_title,
                :minimum_cgpa,
                :location,
                :experience_required,
                :source_url,
                :apply_url,
                :posted_date,
                SYSDATE,
                :status,
                :source_id,
                :external_job_id,
                SYSDATE,
                SYSDATE,
                :description
            )
        """, {
            **values,
            "job_id": new_job_id
        })

        return new_job_id, "INSERTED"

    # ========================================================
    # SKILL METHODS
    # ========================================================

    def get_available_skills(self, cursor):

        cursor.execute("""
            SELECT
                SKILL_ID,
                SKILL_NAME,
                SKILL_CATEGORY
            FROM SKILLS
            ORDER BY SKILL_ID
        """)

        rows = cursor.fetchall()

        return [
            (skill_id, skill_name, category)
            for skill_id, skill_name, category in rows
            if skill_name
            and str(skill_name).strip().lower() != "ats"
        ]

    def skill_matches_text(self, skill_name, text):

        if not skill_name or not text:
            return False

        skill_name = str(skill_name).strip()

        patterns = self.skill_patterns.get(skill_name)

        if patterns is None:

            escaped_name = re.escape(skill_name)

            patterns = [
                r"(?<![a-z0-9])"
                + escaped_name
                + r"(?![a-z0-9])"
            ]

        return any(
            re.search(
                pattern,
                text,
                flags=re.IGNORECASE
            )
            for pattern in patterns
        )

    def extract_skills_from_text(
        self,
        text,
        available_skills
    ):

        if not text:
            return []

        matched_skill_ids = []

        for skill_id, skill_name, category in available_skills:

            if not skill_name:
                continue

            if str(skill_name).strip().lower() == "ats":
                continue

            if self.skill_matches_text(
                skill_name,
                text
            ):
                matched_skill_ids.append(skill_id)

        return list(dict.fromkeys(matched_skill_ids))

    def extract_job_skill_requirements(
        self,
        description,
        available_skills=None
    ):
        """
        Return separate required and preferred skill IDs.

        Only explicitly labelled qualification sections are used.
        Company introductions and responsibilities are not treated
        as mandatory skill requirements.
        """

        if not description:
            return {
                "required_skill_ids": [],
                "preferred_skill_ids": []
            }

        if available_skills is None:

            connection = get_connection()
            cursor = None

            try:
                cursor = connection.cursor()

                available_skills = self.get_available_skills(
                    cursor
                )

            finally:

                if cursor is not None:
                    cursor.close()

                connection.close()

        sections = self.get_description_sections(
            description
        )

        required_text = " ".join(
            sections["required"]
        )

        preferred_text = " ".join(
            sections["preferred"]
        )

        required_ids = self.extract_skills_from_text(
            required_text,
            available_skills
        )

        preferred_ids = self.extract_skills_from_text(
            preferred_text,
            available_skills
        )

        # If a skill is explicitly required, it should not also
        # be counted as preferred.
        required_set = set(required_ids)

        preferred_ids = [
            skill_id
            for skill_id in preferred_ids
            if skill_id not in required_set
        ]

        return {
            "required_skill_ids": required_ids,
            "preferred_skill_ids": preferred_ids
        }

    def extract_job_skills(
        self,
        description,
        available_skills=None
    ):
        """
        Compatibility method.
        Returns required skill IDs only.
        """

        result = self.extract_job_skill_requirements(
            description,
            available_skills
        )

        return result["required_skill_ids"]

    # ========================================================
    # SAVE SKILLS FOR ONE JOB
    # ========================================================

    def refresh_job_skills(
        self,
        cursor,
        job_id,
        description,
        available_skills
    ):
        """
        Replace required and preferred skill mappings
        for one job.
        """

        result = self.extract_job_skill_requirements(
            description,
            available_skills
        )

        required_ids = result["required_skill_ids"]
        preferred_ids = result["preferred_skill_ids"]

        cursor.execute("""
            DELETE FROM JOB_SKILLS
            WHERE JOB_ID = :job_id
        """, {
            "job_id": job_id
        })

        cursor.execute("""
            DELETE FROM JOB_PREFERRED_SKILLS
            WHERE JOB_ID = :job_id
        """, {
            "job_id": job_id
        })

        if required_ids:

            required_rows = [
                (job_id, skill_id)
                for skill_id in required_ids
            ]

            cursor.executemany("""
                INSERT INTO JOB_SKILLS (
                    JOB_ID,
                    SKILL_ID
                )
                VALUES (
                    :1,
                    :2
                )
            """, required_rows)

        if preferred_ids:

            preferred_rows = [
                (job_id, skill_id)
                for skill_id in preferred_ids
            ]

            cursor.executemany("""
                INSERT INTO JOB_PREFERRED_SKILLS (
                    JOB_ID,
                    SKILL_ID
                )
                VALUES (
                    :1,
                    :2
                )
            """, preferred_rows)

        return {
            "required_count": len(required_ids),
            "preferred_count": len(preferred_ids)
        }

    # ========================================================
    # PREVIEW EXISTING JOB SKILLS
    # ========================================================

    def preview_existing_job_skills(
        self,
        external_job_ids=None
    ):
        """
        Preview the three Cloudflare jobs by default.
        No database records are modified.
        """

        if external_job_ids is None:

            external_job_ids = [
                "7736431",
                "8170775",
                "8224347"
            ]

        if not external_job_ids:
            logger.warning("No external job IDs supplied.")
            return []

        connection = get_connection()
        cursor = connection.cursor()

        try:

            available_skills = self.get_available_skills(
                cursor
            )

            bind_names = [
                f":id{i}"
                for i in range(len(external_job_ids))
            ]

            bind_values = {
                f"id{i}": str(external_id)
                for i, external_id in enumerate(external_job_ids)
            }

            sql = f"""
                SELECT
                    JOB_ID,
                    JOB_TITLE,
                    EXTERNAL_JOB_ID,
                    DESCRIPTION
                FROM JOBS
                WHERE EXTERNAL_JOB_ID IN (
                    {", ".join(bind_names)}
                )
                ORDER BY JOB_ID
            """

            cursor.execute(sql, bind_values)

            jobs = cursor.fetchall()

            results = []

            for (
                job_id,
                job_title,
                external_id,
                description
            ) in jobs:

                extraction = self.extract_job_skill_requirements(
                    description,
                    available_skills
                )

                required_ids = extraction["required_skill_ids"]
                preferred_ids = extraction["preferred_skill_ids"]

                skill_name_map = {
                    skill_id: skill_name
                    for skill_id, skill_name, category
                    in available_skills
                }

                required_names = [
                    skill_name_map[skill_id]
                    for skill_id in required_ids
                    if skill_id in skill_name_map
                ]

                preferred_names = [
                    skill_name_map[skill_id]
                    for skill_id in preferred_ids
                    if skill_id in skill_name_map
                ]

                result = {
                    "job_id": job_id,
                    "job_title": job_title,
                    "external_job_id": external_id,
                    "required_skill_ids": required_ids,
                    "required_skills": required_names,
                    "preferred_skill_ids": preferred_ids,
                    "preferred_skills": preferred_names
                }

                results.append(result)

                logger.info("--------------------------------")
                logger.info("Job ID: %s", job_id)
                logger.info("Title: %s", job_title)
                logger.info(
                    "Required skills: %s",
                    required_names
                )
                logger.info(
                    "Preferred skills: %s",
                    preferred_names
                )

            logger.info(
                "Preview completed. No database records were changed."
            )

            return results

        finally:
            cursor.close()
            connection.close()

    # ========================================================
    # PREVIEW / RE-EXTRACT ALL EXISTING JOBS
    # ========================================================

    def reextract_existing_job_skills(
        self,
        confirm=False
    ):
        """
        Rebuild both JOB_SKILLS and JOB_PREFERRED_SKILLS.

        confirm=False: preview only.
        confirm=True: update stored job mappings.

        Does not fetch external APIs.
        """

        connection = get_connection()
        cursor = connection.cursor()

        try:

            available_skills = self.get_available_skills(
                cursor
            )

            cursor.execute("""
                SELECT
                    JOB_ID,
                    DESCRIPTION
                FROM JOBS
                WHERE DESCRIPTION IS NOT NULL
                ORDER BY JOB_ID
            """)

            jobs = cursor.fetchall()

            required_rows = []
            preferred_rows = []
            delete_rows = []

            jobs_with_required = 0
            jobs_with_preferred = 0
            jobs_without_requirements = 0

            for job_id, description in jobs:

                extraction = self.extract_job_skill_requirements(
                    description,
                    available_skills
                )

                required_ids = extraction["required_skill_ids"]
                preferred_ids = extraction["preferred_skill_ids"]

                delete_rows.append((job_id,))

                if required_ids:
                    jobs_with_required += 1

                    for skill_id in required_ids:
                        required_rows.append(
                            (job_id, skill_id)
                        )

                if preferred_ids:
                    jobs_with_preferred += 1

                    for skill_id in preferred_ids:
                        preferred_rows.append(
                            (job_id, skill_id)
                        )

                if not required_ids and not preferred_ids:
                    jobs_without_requirements += 1

            logger.info("========== SKILL RE-EXTRACTION ==========")
            logger.info("Jobs processed: %s", len(jobs))
            logger.info(
                "Jobs with required skills: %s",
                jobs_with_required
            )
            logger.info(
                "Jobs with preferred skills: %s",
                jobs_with_preferred
            )
            logger.info(
                "Jobs without detected requirements: %s",
                jobs_without_requirements
            )
            logger.info(
                "Required mappings: %s",
                len(required_rows)
            )
            logger.info(
                "Preferred mappings: %s",
                len(preferred_rows)
            )

            if not confirm:

                logger.warning(
                    "PREVIEW ONLY: No database records were changed."
                )

                return {
                    "preview_only": True,
                    "jobs_processed": len(jobs),
                    "jobs_with_required": jobs_with_required,
                    "jobs_with_preferred": jobs_with_preferred,
                    "jobs_without_requirements": jobs_without_requirements,
                    "required_mappings": len(required_rows),
                    "preferred_mappings": len(preferred_rows)
                }

            # Delete old mappings from both tables.
            if delete_rows:

                cursor.executemany("""
                    DELETE FROM JOB_SKILLS
                    WHERE JOB_ID = :1
                """, delete_rows)

                cursor.executemany("""
                    DELETE FROM JOB_PREFERRED_SKILLS
                    WHERE JOB_ID = :1
                """, delete_rows)

            # Insert new required mappings.
            if required_rows:

                cursor.executemany("""
                    INSERT INTO JOB_SKILLS (
                        JOB_ID,
                        SKILL_ID
                    )
                    VALUES (
                        :1,
                        :2
                    )
                """, required_rows)

            # Insert new preferred mappings.
            if preferred_rows:

                cursor.executemany("""
                    INSERT INTO JOB_PREFERRED_SKILLS (
                        JOB_ID,
                        SKILL_ID
                    )
                    VALUES (
                        :1,
                        :2
                    )
                """, preferred_rows)

            connection.commit()

            logger.info(
                "Required and preferred skill mappings updated successfully."
            )

            return {
                "preview_only": False,
                "jobs_processed": len(jobs),
                "jobs_with_required": jobs_with_required,
                "jobs_with_preferred": jobs_with_preferred,
                "jobs_without_requirements": jobs_without_requirements,
                "required_mappings": len(required_rows),
                "preferred_mappings": len(preferred_rows)
            }

        except Exception:

            connection.rollback()

            logger.exception(
                "Skill re-extraction failed. Changes rolled back."
            )

            raise

        finally:
            cursor.close()
            connection.close()

    # ========================================================
    # SOURCE PROCESSING
    # ========================================================

    def get_active_sources(self, connection):

        return self.registry.load_active_sources(
            connection
        )

    def get_raw_job_list(self, response):

        if response is None:
            return []

        if isinstance(response, list):
            return response

        if isinstance(response, dict):

            if isinstance(response.get("jobs"), list):
                return response["jobs"]

            if isinstance(response.get("data"), list):
                return response["data"]

            if isinstance(response.get("results"), list):
                return response["results"]

        logger.warning(
            "Unsupported API response structure."
        )

        return []

    def process_source(
        self,
        cursor,
        source_config,
        available_roles,
        available_skills
    ):

        source_type = source_config.get("source_type")

        source_handler = self.registry.get_source(
            source_type
        )

        if source_handler is None:

            logger.warning(
                "No handler available for source type: %s",
                source_type
            )

            return {
                "fetched": 0,
                "inserted": 0,
                "updated": 0,
                "skipped": 0,
                "required_skills": 0,
                "preferred_skills": 0
            }

        logger.info(
            "Processing source: %s",
            source_config.get("source_name")
        )

        response = source_handler.fetch_jobs(
            source_config
        )

        raw_jobs = self.get_raw_job_list(
            response
        )

        results = {
            "fetched": len(raw_jobs),
            "inserted": 0,
            "updated": 0,
            "skipped": 0,
            "required_skills": 0,
            "preferred_skills": 0
        }

        for raw_job in raw_jobs:

            try:

                normalized_job = source_handler.normalize_job(
                    raw_job,
                    source_config
                )

                if not normalized_job:
                    results["skipped"] += 1
                    continue

                normalized_job["source_id"] = (
                    source_config.get("source_id")
                )

                normalized_job["company_id"] = (
                    normalized_job.get("company_id")
                    or source_config.get("company_id")
                )

                role_id = self.map_job_role(
                    normalized_job.get("job_title"),
                    available_roles,
                    normalized_job.get("description")
                )

                job_id, action = self.save_job(
                    cursor,
                    normalized_job,
                    role_id
                )

                if action == "SKIPPED" or job_id is None:
                    results["skipped"] += 1
                    continue

                if action == "INSERTED":
                    results["inserted"] += 1

                elif action == "UPDATED":
                    results["updated"] += 1

                skill_result = self.refresh_job_skills(
                    cursor,
                    job_id,
                    normalized_job.get("description"),
                    available_skills
                )

                results["required_skills"] += (
                    skill_result["required_count"]
                )

                results["preferred_skills"] += (
                    skill_result["preferred_count"]
                )

            except Exception:

                logger.exception(
                    "Could not process job from source %s",
                    source_config.get("source_name")
                )

                results["skipped"] += 1

        return results

    # ========================================================
    # EXISTING JOB ROLE RECLASSIFICATION
    # ========================================================

    
    # ========================================================
    # EXISTING JOB ROLE RECLASSIFICATION
    # ========================================================

    def reclassify_existing_jobs(
        self,
        confirm=False
    ):
        """
        Safely classify existing jobs.

        confirm=False:
            Preview only. No database changes.

        confirm=True:
            Add role mappings only to jobs whose existing
            ROLE_ID is NULL.

        Existing valid ROLE_ID values are never overwritten.
        Does not fetch external APIs.
        Does not modify skill mappings.
        """

        connection = get_connection()
        cursor = connection.cursor()

        try:

            available_roles = self.get_available_roles(
                cursor
            )

            cursor.execute("""
                SELECT
                    JOB_ID,
                    JOB_TITLE,
                    DESCRIPTION,
                    ROLE_ID
                FROM JOBS
                ORDER BY JOB_ID
            """)

            jobs = cursor.fetchall()

            # Only jobs with NULL ROLE_ID and a confident
            # new classification will be updated.
            update_rows = []

            mapped = 0
            unmapped = 0

            changed = 0
            new_mappings = 0
            existing_mappings_preserved = 0

            logger.info("========== ROLE CLASSIFICATION PREVIEW ==========")

            for (
                job_id,
                job_title,
                description,
                old_role_id
            ) in jobs:

                new_role_id = self.map_job_role(
                    job_title,
                    available_roles,
                    description
                )

                # Classifier could not identify a role.
                if new_role_id is None:

                    unmapped += 1

                    # Existing mappings must not be removed.
                    if old_role_id is not None:
                        existing_mappings_preserved += 1

                    continue

                mapped += 1

                # No existing mapping.
                if old_role_id is None:

                    new_mappings += 1

                    update_rows.append(
                        (new_role_id, job_id)
                    )

                    logger.info(
                        "NEW ROLE MAPPING | JOB_ID=%s | "
                        "TITLE=%s | NEW_ROLE_ID=%s",
                        job_id,
                        job_title,
                        new_role_id
                    )

                # Existing mapping is different.
                elif new_role_id != old_role_id:

                    changed += 1
                    existing_mappings_preserved += 1

                    # Diagnostic only. Do not overwrite.
                    logger.info(
                        "ROLE CHANGE REVIEW | JOB_ID=%s | "
                        "TITLE=%s | OLD_ROLE_ID=%s | "
                        "NEW_ROLE_ID=%s | ACTION=KEEP_EXISTING",
                        job_id,
                        job_title,
                        old_role_id,
                        new_role_id
                    )

                else:

                    existing_mappings_preserved += 1

            logger.info("==============================================")
            logger.info("Total jobs: %s", len(jobs))
            logger.info("Classifier mapped jobs: %s", mapped)
            logger.info("Classifier unmapped jobs: %s", unmapped)
            logger.info("Role changes requiring review: %s", changed)
            logger.info("New mappings available: %s", new_mappings)
            logger.info(
                "Existing mappings preserved: %s",
                existing_mappings_preserved
            )

            if not confirm:

                logger.warning(
                    "PREVIEW ONLY: JOBS table was not modified."
                )

                return {
                    "preview_only": True,
                    "total": len(jobs),
                    "mapped": mapped,
                    "unmapped": unmapped,
                    "changed": changed,
                    "new_mappings": new_mappings,
                    "existing_mappings_preserved":
                        existing_mappings_preserved
                }

            # Update only jobs whose ROLE_ID was previously NULL.
            if update_rows:

                cursor.executemany("""
                    UPDATE JOBS
                    SET
                        ROLE_ID = :1,
                        UPDATED_AT = SYSDATE
                    WHERE JOB_ID = :2
                      AND ROLE_ID IS NULL
                """, update_rows)

            connection.commit()

            logger.info(
                "Safe role classification completed."
            )

            logger.info(
                "New role mappings applied: %s",
                new_mappings
            )

            logger.info(
                "Existing role mappings were preserved."
            )

            return {
                "preview_only": False,
                "total": len(jobs),
                "mapped": mapped,
                "unmapped": unmapped,
                "changed": changed,
                "new_mappings": new_mappings,
                "existing_mappings_preserved":
                    existing_mappings_preserved
            }

        except Exception:

            connection.rollback()

            logger.exception(
                "Role reclassification failed. "
                "Changes rolled back."
            )

            raise

        finally:
            cursor.close()
            connection.close()


    # ========================================================
    # MAIN UPDATE PROCESS
    # ========================================================

    def update_all_jobs(self):
        """
        Fetch and update jobs from all active sources.

        This method calls external job APIs.
        Do not use it for existing-job re-extraction.
        """

        connection = get_connection()
        cursor = connection.cursor()

        try:

            available_roles = self.get_available_roles(
                cursor
            )

            available_skills = self.get_available_skills(
                cursor
            )

            sources = self.get_active_sources(
                connection
            )

            if not sources:

                logger.warning(
                    "No active job sources found."
                )

                return

            total_results = {
                "fetched": 0,
                "inserted": 0,
                "updated": 0,
                "skipped": 0,
                "required_skills": 0,
                "preferred_skills": 0
            }

            logger.info(
                "Active sources found: %s",
                len(sources)
            )

            for source_config in sources:

                try:

                    results = self.process_source(
                        cursor,
                        source_config,
                        available_roles,
                        available_skills
                    )

                    connection.commit()

                    for key in total_results:
                        total_results[key] += results[key]

                    logger.info(
                        "Source result: %s",
                        source_config.get("source_name")
                    )

                    logger.info(
                        "Fetched: %s | Inserted: %s | "
                        "Updated: %s | Skipped: %s | "
                        "Required mappings: %s | "
                        "Preferred mappings: %s",
                        results["fetched"],
                        results["inserted"],
                        results["updated"],
                        results["skipped"],
                        results["required_skills"],
                        results["preferred_skills"]
                    )

                except Exception:

                    connection.rollback()

                    logger.exception(
                        "Source processing failed: %s",
                        source_config.get("source_name")
                    )

            logger.info(
                "========== UPDATE SUMMARY =========="
            )

            for key, value in total_results.items():
                logger.info("%s: %s", key, value)

            logger.info(
                "====================================="
            )

            return total_results

        except Exception:

            connection.rollback()

            logger.exception(
                "Job update process failed."
            )

            raise

        finally:
            cursor.close()
            connection.close()


# ============================================================
# MAIN ENTRY POINT
# ============================================================

if __name__ == "__main__":

    updater = JobUpdater()

    # Running this file directly fetches external jobs.
    # Do not run this for existing-job re-extraction.

    updater.update_all_jobs()
