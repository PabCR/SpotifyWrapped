from django import forms

class FeedbackForm(forms.Form):
    """
    A form for users to provide feedback.

    Fields:
        email (EmailField): The user's email address. This field is required.
        message (CharField): The user's feedback message. This field is required and uses a Textarea widget.
    """
    email = forms.EmailField(label="Your Email", required=True)
    message = forms.CharField(label="Feedback", widget=forms.Textarea, required=True)