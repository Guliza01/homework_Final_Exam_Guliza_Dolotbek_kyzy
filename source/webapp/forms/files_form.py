from django import forms
from webapp.models import Files

class FilesForm(forms.ModelForm):
    class Meta:
        model = Files
        fields = ['title', 'file', 'visibility']

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if not user or not user.is_authenticated:
            self.fields.pop("visibility")




