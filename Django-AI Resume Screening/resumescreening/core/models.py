from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

JOB_ROLE_CHOICES = [
    ("Python Developer", "Python Developer"),
    ("Web Developer", "Web Developer"),
    ("Full Stack Developer", "Full Stack Developer"),
    ("Data Analyst", "Data Analyst"),
    # add others...
]

class Candidate(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=200)
    email = models.EmailField()
    job_role = models.CharField(max_length=100, choices=JOB_ROLE_CHOICES, default="Python Developer")
    resume = models.FileField(upload_to='resumes/')
    extracted_text = models.TextField(blank=True, null=True)
    score = models.FloatField(blank=True, null=True)
    applied_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.job_role})"
