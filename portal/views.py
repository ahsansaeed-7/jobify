from bson import ObjectId
from bson.errors import InvalidId
from datetime import datetime, timezone
from django.conf import settings
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.core.files.storage import FileSystemStorage
from django.utils.text import get_valid_filename
from .db import users, jobs, applications
from .emails import send_application_email, send_status_email, send_welcome_email
from .security import hash_password, verify_password

def current_user(request):
    uid = request.session.get("user_id")
    if not uid:
        return None
    try:
        return users.find_one({"_id": ObjectId(uid)})
    except InvalidId:
        return None

def public_job(job):
    job["id"] = str(job["_id"])
    return job

def home(request):
    featured = [public_job(j) for j in jobs.find({"active": True}).sort("created_at", -1).limit(6)]
    return render(request, "home.html", {"jobs": featured, "user": current_user(request)})

def job_list(request):
    q = request.GET.get("q", "").strip()
    query = {"active": True}
    if q:
        query["$or"] = [
            {"title": {"$regex": q, "$options": "i"}},
            {"company": {"$regex": q, "$options": "i"}},
            {"location": {"$regex": q, "$options": "i"}},
        ]
    results = [public_job(j) for j in jobs.find(query).sort("created_at", -1)]
    return render(request, "jobs.html", {"jobs": results, "q": q, "user": current_user(request)})

def job_detail(request, job_id):
    try:
        job = jobs.find_one({"_id": ObjectId(job_id), "active": True})
    except InvalidId:
        job = None
    if not job:
        messages.error(request, "That job could not be found.")
        return redirect("jobs")
    job = public_job(job)
    user = current_user(request)
    already_applied = bool(user and applications.find_one({"job_id": job_id, "candidate_id": str(user["_id"])}))
    return render(request, "job_detail.html", {"job": job, "user": user, "already_applied": already_applied})

def register(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        if not name or not email or len(password) < 8:
            messages.error(request, "Enter your name, email and a password of at least 8 characters.")
        elif users.find_one({"email": email}):
            messages.error(request, "An account with this email already exists.")
        else:
            result = users.insert_one({
                "name": name, "email": email, "password_hash": hash_password(password),
                "role": "candidate", "phone": "", "education": "", "skills": "",
                "cv": "", "created_at": datetime.now(timezone.utc)
            })
            request.session["user_id"] = str(result.inserted_id)
            send_welcome_email(name, email, request.build_absolute_uri("/").rstrip("/"))
            return redirect("profile")
    return render(request, "register.html", {"user": current_user(request)})

def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        user = users.find_one({"email": email})
        if user and verify_password(password, user.get("password_hash")):
            request.session["user_id"] = str(user["_id"])
            return redirect("admin_dashboard" if user.get("role") == "admin" else "home")
        messages.error(request, "Invalid email or password.")
    return render(request, "login.html", {"user": current_user(request)})

def logout_view(request):
    request.session.flush()
    return redirect("home")

def profile(request):
    user = current_user(request)
    if not user:
        return redirect("login")
    if request.method == "POST":
        update = {
            "name": request.POST.get("name", "").strip(),
            "phone": request.POST.get("phone", "").strip(),
            "education": request.POST.get("education", "").strip(),
            "skills": request.POST.get("skills", "").strip(),
        }
        cv = request.FILES.get("cv")
        if cv:
            if cv.size > 5 * 1024 * 1024 or not cv.name.lower().endswith(".pdf"):
                messages.error(request, "CV must be a PDF file smaller than 5 MB.")
                return render(request, "profile.html", {"user": user})
            fs = FileSystemStorage(location=settings.MEDIA_ROOT / "cvs")
            filename = fs.save(get_valid_filename(f"{user['_id']}_{cv.name}"), cv)
            update["cv"] = "cvs/" + filename
        users.update_one({"_id": user["_id"]}, {"$set": update})
        messages.success(request, "Your profile has been updated.")
        return redirect("profile")
    return render(request, "profile.html", {"user": user})

def apply_job(request, job_id):
    user = current_user(request)
    if not user:
        return redirect("login")
    if user.get("role") != "candidate":
        messages.error(request, "Only candidates can apply for jobs.")
        return redirect("jobs")
    if not user.get("cv"):
        messages.error(request, "Please upload your PDF CV in your profile before applying.")
        return redirect("profile")
    job = jobs.find_one({"_id": ObjectId(job_id), "active": True})
    if not job:
        messages.error(request, "Job is no longer available.")
        return redirect("jobs")
    application = {
        "job_id": job_id, "job_title": job["title"], "company": job["company"],
        "job_type": job.get("job_type", ""), "salary": job.get("salary", ""),
        "location": job.get("location", ""),
        "candidate_id": str(user["_id"]), "candidate_name": user["name"],
        "candidate_email": user["email"], "cv": user["cv"],
        "status": "Pending", "created_at": datetime.now(timezone.utc)
    }
    try:
        applications.insert_one(application)
    except Exception:
        messages.warning(request, "You have already applied for this job.")
        return redirect("my_applications")
    messages.success(request, "Application submitted successfully.")
    send_application_email(application, request.build_absolute_uri("/").rstrip("/"))
    return redirect("my_applications")

def my_applications(request):
    user = current_user(request)
    if not user:
        return redirect("login")
    rows = list(applications.find({"candidate_id": str(user["_id"])}).sort("created_at", -1))
    for row in rows:
        row["id"] = str(row["_id"])
    return render(request, "my_applications.html", {"applications": rows, "user": user})

def admin_required(request):
    user = current_user(request)
    return user if user and user.get("role") == "admin" else None

def admin_dashboard(request):
    user = admin_required(request)
    if not user:
        messages.error(request, "Please sign in with an admin account.")
        return redirect("login")
    all_jobs = [public_job(j) for j in jobs.find().sort("created_at", -1)]
    apps = list(applications.find().sort("created_at", -1))
    for a in apps:
        a["id"] = str(a["_id"])
    return render(request, "admin_dashboard.html", {
        "user": user, "jobs": all_jobs, "applications": apps,
        "candidate_count": users.count_documents({"role": "candidate"}),
        "application_count": applications.count_documents({})
    })

def add_job(request):
    user = admin_required(request)
    if not user:
        return redirect("login")
    if request.method == "POST":
        required = ["title", "company", "location", "job_type", "salary", "description", "requirements"]
        data = {key: request.POST.get(key, "").strip() for key in required}
        if not all(data.values()):
            messages.error(request, "Please complete all job fields.")
        else:
            data.update({"active": True, "created_at": datetime.now(timezone.utc)})
            jobs.insert_one(data)
            messages.success(request, "Job published.")
            return redirect("admin_dashboard")
    return render(request, "add_job.html", {"user": user})

@require_POST
def delete_job(request, job_id):
    if not admin_required(request):
        return redirect("login")
    try:
        jobs.update_one({"_id": ObjectId(job_id)}, {"$set": {"active": False}})
        messages.success(request, "Job removed from public listings.")
    except InvalidId:
        messages.error(request, "Invalid job.")
    return redirect("admin_dashboard")

@require_POST
def update_application(request, application_id, status):
    if not admin_required(request):
        return redirect("login")
    allowed = ["Under Review", "Shortlisted", "Rejected", "Accepted"]
    if status not in allowed:
        messages.error(request, "Invalid status.")
    else:
        try:
            applications.update_one({"_id": ObjectId(application_id)}, {"$set": {"status": status}})
            application = applications.find_one({"_id": ObjectId(application_id)})
            if application:
                send_status_email(application, status, request.build_absolute_uri("/").rstrip("/"))
            messages.success(request, "Application status updated.")
        except InvalidId:
            messages.error(request, "Invalid application.")
    return redirect("admin_dashboard")
