from django import forms


class AssistantForm(forms.Form):

    user_text = forms.CharField(
        label="Enter your text",
        min_length=3,
        max_length=1000,
        widget=forms.Textarea(
            attrs={
                "rows": 6,
                "placeholder": "Enter your text, question, article or paragraph here...",
                "class": "text-input",
                "maxlength": "1000",
            }
        ),
    )

    ACTION_CHOICES = [
        ("summarize", "Summarize"),
        ("explain", "Explain"),
        ("translate", "Translate"),
    ]

    action = forms.ChoiceField(choices=ACTION_CHOICES, label="Select Action")
