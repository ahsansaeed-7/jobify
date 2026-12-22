from django.db import models


class User(models.Model):
    id = models.CharField(primary_key=True, max_length=24)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=255)
    role = models.CharField(max_length=30, default="candidate")
    phone = models.CharField(max_length=50, blank=True, default="")
    education = models.TextField(blank=True, default="")
    skills = models.TextField(blank=True, default="")
    cv = models.CharField(max_length=500, blank=True, default="")
    created_at = models.DateTimeField()

    class Meta:
        db_table = "users"


class Job(models.Model):
    id = models.CharField(primary_key=True, max_length=24)
    title = models.CharField(max_length=255)
    company = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    job_type = models.CharField(max_length=100, blank=True, default="")
    salary = models.CharField(max_length=100, blank=True, default="")
    description = models.TextField(blank=True, default="")
    requirements = models.TextField(blank=True, default="")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField()

    class Meta:
        db_table = "jobs"


class Application(models.Model):
    id = models.CharField(primary_key=True, max_length=24)
    job_id = models.CharField(max_length=24)
    job_title = models.CharField(max_length=255)
    company = models.CharField(max_length=255)
    job_type = models.CharField(max_length=100, blank=True, default="")
    salary = models.CharField(max_length=100, blank=True, default="")
    location = models.CharField(max_length=255, blank=True, default="")
    candidate_id = models.CharField(max_length=24)
    candidate_name = models.CharField(max_length=255)
    candidate_email = models.EmailField()
    cv = models.CharField(max_length=500, blank=True, default="")
    status = models.CharField(max_length=50, default="Pending")
    created_at = models.DateTimeField()

    class Meta:
        db_table = "applications"
        constraints = [
            models.UniqueConstraint(
                fields=["job_id", "candidate_id"],
                name="unique_job_candidate_application"
            )
        ]