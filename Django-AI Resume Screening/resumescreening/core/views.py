from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.core.mail import send_mail
from django.http import HttpResponse
from .forms import ResumeForm
from .models import Candidate
from .utils import extract_text_from_pdf, extract_text_from_docx, calculate_score
import os


# ---------------- PUBLIC PAGES ----------------

def home(request):
    return render(request, "home.html")


def about(request):
    return render(request, "about.html")


def signup_page(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('/')
    else:
        form = UserCreationForm()
    return render(request, "signup.html", {"form": form})


# ---------------- USER SIDE ----------------

@login_required
def upload_resume(request):

    # If admin accidentally enters this page → redirect to admin dashboard
    if request.user.is_staff:
        return redirect('/admin-dashboard/')

    if request.method == "POST":
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():

            candidate = form.save(commit=False)
            candidate.user = request.user
            candidate.save()

            # Extract Resume Text
            file_path = candidate.resume.path
            ext = os.path.splitext(file_path)[1].lower()

            if ext == ".pdf":
                text = extract_text_from_pdf(file_path)
            elif ext == ".docx":
                text = extract_text_from_docx(file_path)
            else:
                text = "Unsupported file format"

            # Job Descriptions
            JOBS = {
                "Python Developer": "Python, Django, API, SQL, Git",
                "Web Developer": "HTML, CSS, JS, Bootstrap",
                "Full Stack Developer": "React, Django, API, SQL",
                "Data Analyst": "Python, Pandas, Excel, BI"
            }

            score = calculate_score(text, JOBS.get(candidate.job_role, ""))

            candidate.extracted_text = text
            candidate.score = score
            candidate.save()

            return render(request, "upload_success.html", {"text": text})

    else:
        form = ResumeForm()

    return render(request, "upload.html", {"form": form})


@login_required
def candidates_list(request):

    # Only show user's own uploads
    if request.user.is_staff:
        return redirect('/admin-dashboard/')

    candidates = Candidate.objects.filter(user=request.user)

    role = request.GET.get('role', '')
    if role:
        candidates = candidates.filter(job_role=role)

    return render(request, "candidates.html", {"candidates": candidates})


@login_required
def candidate_detail(request, id):

    # If admin → any candidate
    if request.user.is_staff:
        candidate = get_object_or_404(Candidate, id=id)

    # If normal user → only his own
    else:
        candidate = get_object_or_404(Candidate, id=id, user=request.user)

    return render(request, "candidate_detail.html", {"candidate": candidate})



# ---------------- ADMIN PANEL ----------------

@staff_member_required
def admin_dashboard(request):
    role = request.GET.get("role", "")
    candidates = Candidate.objects.all()

    if role:
        candidates = candidates.filter(job_role=role)

    return render(request, "admin_panel/admin_dashboard.html", {
        "candidates": candidates
    })


@staff_member_required
def admin_view_candidate(request, id):
    candidate = get_object_or_404(Candidate, id=id)

    return render(request, "admin_panel/admin_candidate_detail.html", {
        "candidate": candidate
    })
