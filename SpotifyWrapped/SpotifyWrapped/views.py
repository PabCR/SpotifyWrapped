from django.shortcuts import render, redirect
from django.core.mail import send_mail
from .forms import FeedbackForm
from django.conf import settings
# views.py


def home(request):
    return render(request, 'SpotifyWrapped/home.html')

def contact_developers(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            message = form.cleaned_data['message']
            
            # Send email
            send_mail(
                subject="New Feedback from Spotify Wrapped User",
                message=f"From: {email}\n\nMessage:\n{message}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=['your_email@example.com'],  # Replace with your email
            )
            
            return redirect('home')  # Redirect to the home page
    else:
        form = FeedbackForm()

    return render(request, 'SpotifyWrapped/contact.html', {'form': form})