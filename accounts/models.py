from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower

class Cohort(models.Model):
    name = models.CharField(max_length=120)
    year_label = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.name

class User(AbstractUser):
    cohort = models.ForeignKey(Cohort, null=True, blank=True, on_delete=models.SET_NULL, related_name="members")
    display_name = models.CharField(max_length=120, blank=True)
    profile_bio = models.CharField(max_length=240, blank=True)
    show_in_directory = models.BooleanField(default=False)
    saved_questions = models.ManyToManyField("questions.Question", blank=True, related_name="saved_by_users")
    saved_study_resources = models.ManyToManyField("curriculum.StudyResource", blank=True, related_name="saved_by_users")
    saved_topics = models.ManyToManyField("curriculum.Topic", blank=True, related_name="saved_by_users")
    class Meta:
        verbose_name = "user"
        verbose_name_plural = "users"
        constraints = [models.UniqueConstraint(Lower("email"), condition=~Q(email=""), name="accounts_user_email_ci_unique")]
    def __str__(self):
        return self.display_name or self.username
