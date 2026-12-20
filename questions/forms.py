from django import forms

from curriculum.models import Topic
from .models import Question


class QuestionContributionForm(forms.Form):
    topic = forms.ModelChoiceField(queryset=Topic.objects.none())
    prompt = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}))
    options_text = forms.CharField(label="Answer options (one per line)", widget=forms.Textarea(attrs={"rows": 5}), help_text="Add at least two choices, each on its own line.")
    correct_answer_number = forms.IntegerField(label="Correct answer number", min_value=1, help_text="Count the answer choices from the top, starting at 1.")
    explanation = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}))
    source_title = forms.CharField(max_length=250, required=False, label="Reference / source title")
    source_url = forms.URLField(required=False, label="Reference URL")
    origin = forms.ChoiceField(choices=Question.Origin.choices, initial=Question.Origin.STUDENT_SUBMITTED, label="Question origin")
    origin_details = forms.CharField(max_length=250, required=False, label="Origin / provenance details", help_text="State where this came from. Never claim an actual past exam question without documentary evidence.")
    exam_year = forms.IntegerField(required=False, min_value=1900, max_value=2100, label="Exam year (if documented)")
    exam_session = forms.CharField(max_length=100, required=False, label="Exam session (if documented)")
    source_page = forms.CharField(max_length=100, required=False, label="Page / question number (if documented)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["topic"].queryset = Topic.objects.filter(is_published=True, subject__is_active=True, tracks__is_active=True).select_related("subject", "subject__track").prefetch_related("tracks").distinct()

    def clean(self):
        cleaned = super().clean()
        options = [line.strip() for line in cleaned.get("options_text", "").splitlines() if line.strip()]
        answer_number = cleaned.get("correct_answer_number")
        if len(options) < 2:
            self.add_error("options_text", "Please provide at least two answer choices.")
        if answer_number and answer_number > len(options):
            self.add_error("correct_answer_number", "The correct answer number must match one of your choices.")
        if len(set(options)) != len(options):
            self.add_error("options_text", "Answer choices should be distinct.")
        if cleaned.get("origin") == Question.Origin.ACTUAL_PAST_QUESTION and not (cleaned.get("source_title", "").strip() and cleaned.get("origin_details", "").strip()):
            self.add_error("origin", "Actual past RN questions need a documented source title and provenance details.")
        cleaned["parsed_options"] = options
        return cleaned

    def save(self, user, instance=None):
        question = instance or Question()
        question.topic = self.cleaned_data["topic"]
        question.submitted_by = user
        question.prompt = self.cleaned_data["prompt"]
        question.options = self.cleaned_data["parsed_options"]
        question.correct_option = self.cleaned_data["correct_answer_number"] - 1
        question.explanation = self.cleaned_data["explanation"]
        question.source_title = self.cleaned_data["source_title"]
        question.source_url = self.cleaned_data["source_url"]
        question.origin = self.cleaned_data["origin"]
        question.origin_details = self.cleaned_data["origin_details"]
        question.exam_year = self.cleaned_data["exam_year"]
        question.exam_session = self.cleaned_data["exam_session"]
        question.source_page = self.cleaned_data["source_page"]
        question.status = Question.Status.REVIEW
        if instance is not None:
            question.reviewed_by = None
            question.reviewed_at = None
        question.save()
        return question
