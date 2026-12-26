from django import forms
from webapp.models import Files

class FilesForm(forms.ModelForm):
    class Meta:
        model = Files
        exclude = ['author', 'title', 'file', 'created_at']




