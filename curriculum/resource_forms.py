from django import forms

from .models import Topic
from .resources import StudyResource


class StudyResourceContributionForm(forms.ModelForm):
    class Meta:
        model = StudyResource
        fields = ("topic", "title", "resource_type", "description", "resource_url")
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["topic"].queryset = Topic.objects.filter(
            is_published=True, subject__is_active=True, subject__track__is_active=True,
        ).select_related("subject", "subject__track")
