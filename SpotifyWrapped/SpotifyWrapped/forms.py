from django import forms

class FeedbackForm(forms.Form):
    email = forms.EmailField(label="Your Email", required=True)
    message = forms.CharField(label="Feedback", widget=forms.Textarea, required=True)