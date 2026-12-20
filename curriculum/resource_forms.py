from django import forms

from .models import ResourceProvenance, Topic
from .resources import StudyResource


class StudyResourceContributionForm(forms.ModelForm):
    author_or_organisation = forms.CharField(max_length=200, required=False, label="Author / organisation")
    edition = forms.CharField(max_length=120, required=False, label="Edition", help_text="If known.")
    publication_date = forms.CharField(max_length=80, required=False, label="Publication date / year", help_text="If known; do not guess.")
    source_access_notes = forms.CharField(
        label="Source and access details",
        help_text="Where it comes from and how classmates can access it. Mention if access is limited.",
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    rights_status = forms.ChoiceField(
        label="Rights / sharing status",
        choices=ResourceProvenance.RightsStatus.choices,
        help_text="Choose honestly. A reviewer will check this before publication.",
    )
    rights_notes = forms.CharField(
        required=False, label="Licence / permission notes",
        help_text="Any licence, permission details, restrictions, or uncertainty.",
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    class Meta:
        model = StudyResource
        fields = ("topic", "title", "resource_type", "description", "resource_url")
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["topic"].queryset = Topic.objects.filter(
            is_published=True, subject__is_active=True, tracks__is_active=True,
        ).select_related("subject", "subject__track").prefetch_related("tracks").distinct()
