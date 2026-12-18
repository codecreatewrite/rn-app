from django import forms

from curriculum.models import Topic
from .models import Question


class QuestionContributionForm(forms.ModelForm):
    options_text = forms.CharField(
        label="Answer options (one per line)", widget=forms.Textarea(attrs={"rows": 5}),
        help_text="Add at least two choices, each on its own line.",
    )
    correct_answer_number = forms.IntegerField(
        label="Correct answer number", min_value=1,
        help_text="Count the answer choices from the top, starting at 1.",
    )

    class Meta:
        model = Question
        fields = ("topic", "prompt", "explanation", "source_title", "source_url")
        widgets = {
            "prompt": forms.Textarea(attrs={"rows": 3}),
            "explanation": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["topic"].queryset = Topic.objects.filter(
            is_published=True, subject__is_active=True, subject__track__is_active=True,
        ).select_related("subject", "subject__track")
        self.fields["source_title"].required = False
        self.fields["source_url"].required = False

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

    def save(self, commit=True):
        question = super().save(commit=False)
        question.options = self.cleaned_data["parsed_options"]
        question.correct_option = self.cleaned_data["correct_answer_number"] - 1
        question.status = Question.Status.REVIEW
        if commit:
            question.save()
        return question
