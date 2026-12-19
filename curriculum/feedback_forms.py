from django import forms

from .models import LearnerFeedback


class LearnerFeedbackForm(forms.ModelForm):
    class Meta:
        model = LearnerFeedback
        fields = ("category", "message")
        widgets = {
            "message": forms.Textarea(attrs={"rows": 6, "placeholder": "Tell the RN Collective team what happened or what would help. Please do not include patient-identifiable information."}),
        }
        help_texts = {
            "message": "Feedback is visible to the app owner/admin team. Avoid patient details, passwords, or other sensitive information.",
        }
