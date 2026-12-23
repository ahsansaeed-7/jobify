"""Add sample jobs to the database if they do not exist."""

import os
from datetime import datetime, timezone, timedelta
from uuid import uuid4

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "jobify.settings")

import django
django.setup()

from portal.models import Job

SAMPLE_JOBS = [
    {
        "title": "Frontend Developer",
        "company": "PixelWave Labs",
        "location": "Remote",
        "job_type": "Full-time",
        "salary": "PKR 120,000 - 180,000",
        "description": "Build clean, fast web interfaces with HTML, CSS and JavaScript. Work with designers to turn ideas into responsive pages.",
        "requirements": "2+ years of frontend experience\nStrong HTML, CSS and JavaScript\nExperience with React or similar framework\nGood communication skills",
    },
    {
        "title": "Backend Developer (Python)",
        "company": "CodeNest Systems",
        "location": "Lahore",
        "job_type": "Full-time",
        "salary": "PKR 150,000 - 220,000",
        "description": "Develop and maintain Django services and REST APIs. Manage data storage and improve application performance.",
        "requirements": "3+ years with Python\nExperience with Django and REST APIs\nUnderstanding of database design\nGit workflow knowledge",
    },
    {
        "title": "UI/UX Designer",
        "company": "Bright Studio",
        "location": "Faisalabad",
        "job_type": "Full-time",
        "salary": "PKR 90,000 - 140,000",
        "description": "Design user-friendly websites and mobile apps. Create wireframes, prototypes and polished visual designs.",
        "requirements": "Portfolio of design work\nProficiency in Figma or Adobe XD\nUnderstanding of user research and usability\nAttention to detail",
    },
    {
        "title": "Data Analyst",
        "company": "Insight Metrics",
        "location": "Islamabad",
        "job_type": "Full-time",
        "salary": "PKR 100,000 - 160,000",
        "description": "Collect, clean and analyze business data. Build dashboards and reports that help teams make better decisions.",
        "requirements": "Strong Excel and SQL skills\nExperience with Power BI or Tableau\nBasic Python for data analysis\nGood problem-solving skills",
    },
    {
        "title": "Digital Marketing Executive",
        "company": "GrowthHub Media",
        "location": "Karachi",
        "job_type": "Full-time",
        "salary": "PKR 70,000 - 110,000",
        "description": "Plan and run social media campaigns, track results and improve website traffic. Write clear marketing content.",
        "requirements": "1+ year of digital marketing experience\nKnowledge of SEO and social media ads\nGood writing skills in English and Urdu",
    },
    {
        "title": "Web Development Intern",
        "company": "TechZone",
        "location": "Faisalabad / Remote",
        "job_type": "Internship",
        "salary": "PKR 25,000 - 40,000",
        "description": "Learn web development by working on real projects with the engineering team. Build pages and small features.",
        "requirements": "Basic HTML, CSS and JavaScript\nInterest in learning Django\nGood attitude and willingness to learn",
    },
    {
        "title": "Mobile App Developer (Flutter)",
        "company": "AppForge",
        "location": "Remote",
        "job_type": "Contract",
        "salary": "PKR 150,000 - 250,000",
        "description": "Build cross-platform mobile apps with Flutter. Work closely with the backend team to connect APIs.",
        "requirements": "2+ years of Flutter development\nExperience publishing apps to Play Store\nKnowledge of REST APIs and state management",
    },
    {
        "title": "Customer Support Specialist",
        "company": "HelpDesk Pro",
        "location": "Faisalabad",
        "job_type": "Part-time",
        "salary": "PKR 40,000 - 60,000",
        "description": "Answer customer questions by phone, email and chat. Keep records of issues and follow up until resolved.",
        "requirements": "Good spoken and written English\nBasic computer skills\nFriendly and patient attitude",
    },
]


def seed():
    inserted = 0
    skipped = 0
    now = datetime.now(timezone.utc)
    for index, job in enumerate(SAMPLE_JOBS):
        if Job.objects.filter(title=job["title"], company=job["company"]).exists():
            skipped += 1
            continue
        Job.objects.create(
            id=uuid4().hex[:24],
            active=True,
            created_at=now - timedelta(hours=index),
            **job,
        )
        inserted += 1
    return inserted, skipped


if __name__ == "__main__":
    added, skipped = seed()
    print(f"Jobs added: {added}, already present: {skipped}")
    print(f"Total active jobs: {Job.objects.filter(active=True).count()}")
