import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def _send(subject, to_email, template_name, context):
    """Send a multipart (text + HTML) email. Never raise to the caller."""
    if not to_email:
        logger.warning("Email skipped: no recipient for %s", template_name)
        return False
    try:
        text_body = render_to_string(f"emails/{template_name}.txt", context)
        html_body = render_to_string(f"emails/{template_name}.html", context)
        message = EmailMultiAlternatives(
            subject=subject,
            body=text_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[to_email],
        )
        message.attach_alternative(html_body, "text/html")
        message.send(fail_silently=False)
        logger.info("Email '%s' sent to %s", template_name, to_email)
        return True
    except Exception:
        logger.exception("Email '%s' failed for %s", template_name, to_email)
        return False


def send_welcome_email(name, email, base_url):
    context = {
        "name": name,
        "email": email,
        "base_url": base_url,
        "profile_url": f"{base_url}/profile/",
        "jobs_url": f"{base_url}/jobs/",
    }
    subject = f"Welcome to Jobify, {name}!"
    return _send(subject, email, "welcome", context)


def send_application_email(application, base_url):
    context = {
        "name": application.get("candidate_name", "Candidate"),
        "job_title": application.get("job_title", "the job"),  # noqa: E501
        "company": application.get("company", ""),
        "job_type": application.get("job_type", ""),
        "salary": application.get("salary", ""),
        "status": application.get("status", "Pending"),
        "base_url": base_url,
        "job_url": f"{base_url}/jobs/{application.get('job_id', '')}/",
        "applications_url": f"{base_url}/my-applications/",
    }
    subject = f"Application received: {context['job_title']} at {context['company']}"
    return _send(subject, application.get("candidate_email"), "application", context)


STATUS_CONTENT = {
    "Under Review": {
        "eyebrow": "Application update",
        "heading": "Your application is under review",
        "message": "The employer is reviewing your profile and CV. We will email you when the status changes again.",
        "subject": "Application under review",
        "badge_bg": "#edf5e7",
        "badge_color": "#56862f",
    },
    "Shortlisted": {
        "eyebrow": "Good news",
        "heading": "You have been shortlisted!",
        "message": "Great news! Your profile was shortlisted for this role. The employer may contact you soon for the next step.",
        "subject": "You have been shortlisted",
        "badge_bg": "#e8f7cd",
        "badge_color": "#3f6b1e",
    },
    "Rejected": {
        "eyebrow": "Application update",
        "heading": "Your application was not selected",
        "message": "Thank you for applying. The employer decided to move forward with other candidates. Keep exploring other jobs on Jobify.",
        "subject": "Application update",
        "badge_bg": "#fdeaea",
        "badge_color": "#a23b3b",
    },
    "Accepted": {
        "eyebrow": "Congratulations",
        "heading": "You got the job!",
        "message": "Congratulations! The employer accepted your application for this role. They will contact you soon with the next steps.",
        "subject": "Congratulations, your application was accepted",
        "badge_bg": "#dff7b5",
        "badge_color": "#355f14",
    },
}


def send_status_email(application, status, base_url):
    content = STATUS_CONTENT.get(status)
    if not content:
        return False
    context = {
        "name": application.get("candidate_name", "Candidate"),
        "job_title": application.get("job_title", "the job"),
        "company": application.get("company", ""),
        "status": status,
        "eyebrow": content["eyebrow"],
        "heading": content["heading"],
        "message": content["message"],
        "badge_bg": content["badge_bg"],
        "badge_color": content["badge_color"],
        "base_url": base_url,
        "job_url": f"{base_url}/jobs/{application.get('job_id', '')}/",
        "jobs_url": f"{base_url}/jobs/",
        "applications_url": f"{base_url}/my-applications/",
    }
    subject = f"{content['subject']}: {context['job_title']} at {context['company']}"
    return _send(subject, application.get("candidate_email"), "status", context)
