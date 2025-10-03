from django import forms

class ImageUploadForm(forms.Form):
    image = forms.ImageField()
    task_type = forms.ChoiceField(
        choices=[
            ("resize", "Resize"),
            ("filter", "Filter"),
            ("metadata", "Metadata"),
        ]
    )
    size = forms.CharField(required=False, help_text="Example: 1024x768")
    filter = forms.CharField(required=False, help_text="Example: sepia, blur")
