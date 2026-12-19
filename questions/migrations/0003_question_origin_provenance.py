from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("questions", "0002_question_correction_feedback")]
    operations = [
        migrations.AddField(model_name="question", name="origin", field=models.CharField(choices=[("actual_past_question", "Actual past RN question (documented source required)"), ("lecturer_or_school_mock", "Lecturer / school mock"), ("reviewer_authored", "Reviewer-authored"), ("student_submitted", "Student-submitted"), ("ai_assisted_draft", "AI-assisted draft (must be independently verified)"), ("other_verified_source", "Other verified source")], default="student_submitted", max_length=32)),
        migrations.AddField(model_name="question", name="origin_details", field=models.CharField(blank=True, help_text="Where/how this question originated; do not invent provenance.", max_length=250)),
        migrations.AddField(model_name="question", name="exam_year", field=models.PositiveSmallIntegerField(blank=True, help_text="Only enter a documented year.", null=True)),
        migrations.AddField(model_name="question", name="exam_session", field=models.CharField(blank=True, help_text="Only enter a documented session.", max_length=100)),
        migrations.AddField(model_name="question", name="source_page", field=models.CharField(blank=True, help_text="Page, question number or location, if documented.", max_length=100)),
    ]
