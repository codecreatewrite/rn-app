from django import forms
from .quality_models import QuestionQualityFeedback


class QuestionQualityFeedbackForm(forms.ModelForm):
    class Meta:
        model = QuestionQualityFeedback
        fields = ("rating", "concern", "details", "suggested_correction", "supporting_source")
        widgets = {
            "rating": forms.RadioSelect,
            "details": forms.Textarea(attrs={"rows": 4, "placeholder": "What seems unclear, incorrect, unsupported, or difficult to understand? Avoid patient-identifiable information."}),
            "suggested_correction": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional: suggest clearer wording, an answer, or explanation."}),
            "supporting_source": forms.Textarea(attrs={"rows": 2, "placeholder": "Optional source title, page, URL, or reference."}),
        }
        help_texts = {
            "rating": "Rate clarity and usefulness. This does not determine whether an answer is correct.",
            "concern": "Choose the part needing attention. A concern requires a brief explanation.",
            "supporting_source": "Do not submit copyrighted scans or private/patient information.",
        }

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("concern") != QuestionQualityFeedback.Concern.NONE and not (cleaned.get("details") or "").strip():
            self.add_error("details", "Please describe the concern so a reviewer can investigate it.")
        return cleaned
