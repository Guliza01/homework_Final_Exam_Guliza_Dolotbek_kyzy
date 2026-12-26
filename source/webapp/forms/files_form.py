from django import forms
from webapp.models import Files

class FilesForm(forms.ModelForm):
    class Meta:
        model = Files
        fields = ['title', 'file']




