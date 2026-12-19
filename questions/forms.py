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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["topic"].queryset = Topic.objects.filter(is_published=True, subject__is_active=True, subject__track__is_active=True).select_related("subject", "subject__track")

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
        question.status = Question.Status.REVIEW
        if instance is not None:
            question.reviewed_by = None
            question.reviewed_at = None
        question.save()
        return question
