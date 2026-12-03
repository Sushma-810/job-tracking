"""DEVELOPMENT-ONLY seed data for JobTrack.

Creates one demo user, several applications and interviews. Safe to run more than once:
if the demo user already exists nothing is changed.

    python seed/seed_data.py

!!! DEVELOPMENT ONLY !!!
The demo account password below is public. Never seed a production database with it and
never reuse it anywhere. The script refuses to run when ENVIRONMENT=production.
All names and companies are fictional; the e-mail uses the reserved example.com domain.
"""
import os
import sys
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import create_engine, text

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from argon2 import PasswordHasher  # same algorithm (Argon2id) the backend uses

DEMO_EMAIL = "demo@example.com"
DEMO_NAME = "Demo User"
# DEVELOPMENT ONLY - override with SEED_DEMO_PASSWORD if you prefer.
DEMO_PASSWORD = os.environ.get("SEED_DEMO_PASSWORD") or "DemoPass123"

TODAY = date.today()
NOW = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)


def d(days_ago: int) -> date:
    return TODAY - timedelta(days=days_ago)


def at(days_from_now: int, hour: int = 10) -> datetime:
    return (NOW + timedelta(days=days_from_now)).replace(hour=hour)


# (application fields, [interviews])
APPLICATIONS = [
    (
        dict(company_name="Northwind Labs", job_title="Backend Developer", location="Chennai", job_type="FULL_TIME",
             job_url="https://northwind.example/careers/101", application_date=d(30), salary_range="10-14 LPA",
             status="OFFER", notes="Offer received; negotiating joining date."),
        [
            dict(interview_date=at(-20), interview_type="HR", interviewer="Meera Iyer", result="PASSED",
                 meeting_link="https://meet.example/northwind-hr", notes="Friendly intro call."),
            dict(interview_date=at(-14), interview_type="TECHNICAL", interviewer="Karthik S", result="PASSED",
                 meeting_link="https://meet.example/northwind-tech", notes="FastAPI and SQL questions."),
            dict(interview_date=at(-7), interview_type="FINAL", interviewer="Anita Rao", result="PASSED",
                 meeting_link=None, notes="Culture fit round."),
        ],
    ),
    (
        dict(company_name="Contoso Systems", job_title="Python Engineer", location="Bengaluru", job_type="FULL_TIME",
             job_url="https://contoso.example/jobs/42", application_date=d(18), salary_range="12-16 LPA",
             status="INTERVIEW", notes="Technical round scheduled."),
        [
            dict(interview_date=at(-3), interview_type="HR", interviewer="Rahul Menon", result="PASSED",
                 meeting_link="https://meet.example/contoso-hr", notes=None),
            dict(interview_date=at(3, 15), interview_type="TECHNICAL", interviewer="Divya N", result="PENDING",
                 meeting_link="https://meet.example/contoso-tech", notes="Prepare system design basics."),
        ],
    ),
    (
        dict(company_name="Fabrikam Cloud", job_title="DevOps Engineer", location="Remote", job_type="CONTRACT",
             job_url="https://fabrikam.example/jobs/devops", application_date=d(10), salary_range="9-12 LPA",
             status="SCREENING", notes="Recruiter call done; waiting for next step."),
        [
            dict(interview_date=at(5, 11), interview_type="MANAGERIAL", interviewer="Suresh Kumar", result="PENDING",
                 meeting_link="https://meet.example/fabrikam-mgr", notes=None),
        ],
    ),
    (
        dict(company_name="Tailspin Apps", job_title="Junior Software Engineer", location="Hyderabad",
             job_type="FULL_TIME", job_url="https://tailspin.example/careers/7", application_date=d(7),
             salary_range="6-8 LPA", status="APPLIED", notes=None),
        [],
    ),
    (
        dict(company_name="Wingtip Data", job_title="Data Engineer", location="Pune", job_type="FULL_TIME",
             job_url=None, application_date=d(45), salary_range="11-15 LPA", status="REJECTED",
             notes="Rejected after technical round."),
        [
            dict(interview_date=at(-35), interview_type="TECHNICAL", interviewer="Lakshmi P", result="FAILED",
                 meeting_link=None, notes="Struggled with window functions."),
        ],
    ),
    (
        dict(company_name="Adventure Works Tech", job_title="Software Intern", location="Chennai",
             job_type="INTERNSHIP", job_url="https://adventure.example/intern", application_date=d(60),
             salary_range="25-30k / month", status="ACCEPTED", notes="Accepted internship offer."),
        [
            dict(interview_date=at(-55), interview_type="HR", interviewer="Nisha Thomas", result="PASSED",
                 meeting_link=None, notes=None),
        ],
    ),
    (
        dict(company_name="Litware Innovations", job_title="API Developer", location="Coimbatore", job_type="PART_TIME",
             job_url="https://litware.example/api-dev", application_date=d(2), salary_range=None,
             status="SAVED", notes="Apply before month end."),
        [],
    ),
    (
        dict(company_name="Proseware Digital", job_title="Full Stack Developer", location="Remote",
             job_type="FREELANCE", job_url="https://proseware.example/freelance", application_date=d(5),
             salary_range="Hourly", status="APPLIED", notes="Sent portfolio."),
        [],
    ),
]

INSERT_APPLICATION = text(
    """
    INSERT INTO applications
        (user_id, company_name, job_title, location, job_type, job_url,
         application_date, salary_range, status, notes)
    VALUES
        (:user_id, :company_name, :job_title, :location, :job_type, :job_url,
         :application_date, :salary_range, :status, :notes)
    RETURNING id
    """
)
INSERT_INTERVIEW = text(
    """
    INSERT INTO interviews
        (application_id, interview_date, interview_type, interviewer, meeting_link, notes, result)
    VALUES
        (:application_id, :interview_date, :interview_type, :interviewer, :meeting_link, :notes, :result)
    """
)


def main() -> int:
    if os.environ.get("ENVIRONMENT", "development").lower() in {"production", "prod"}:
        print("Refusing to seed: ENVIRONMENT is production.", file=sys.stderr)
        return 1
    url = os.environ.get("DATABASE_URL")
    if not url:
        print("DATABASE_URL is not set (see .env.example).", file=sys.stderr)
        return 1

    engine = create_engine(url)
    with engine.begin() as conn:  # one transaction: all rows or none
        if conn.execute(text("SELECT 1 FROM users WHERE email = :e"), {"e": DEMO_EMAIL}).first():
            print(f"Demo user {DEMO_EMAIL} already exists - nothing to do.")
            return 0

        user_id = conn.execute(
            text("INSERT INTO users (full_name, email, password_hash) VALUES (:n, :e, :p) RETURNING id"),
            {"n": DEMO_NAME, "e": DEMO_EMAIL, "p": PasswordHasher().hash(DEMO_PASSWORD)},
        ).scalar_one()

        interview_count = 0
        for app_fields, interviews in APPLICATIONS:
            app_id = conn.execute(INSERT_APPLICATION, {"user_id": user_id, **app_fields}).scalar_one()
            for iv in interviews:
                conn.execute(INSERT_INTERVIEW, {"application_id": app_id, **iv})
                interview_count += 1

    print(f"Seeded 1 user, {len(APPLICATIONS)} applications, {interview_count} interviews.")
    print(f"DEVELOPMENT ONLY login: {DEMO_EMAIL} / {DEMO_PASSWORD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
