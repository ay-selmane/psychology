from django import forms
from .models import HelpRequest, Message


class HelpRequestForm(forms.ModelForm):
    class Meta:
        model  = HelpRequest
        fields = ['category', 'subject', 'body']
        widgets = {
            'subject': forms.TextInput(attrs={'placeholder': 'Brief title for your request'}),
            'body':    forms.Textarea(attrs={
                'rows': 5,
                'placeholder': "Describe what's on your mind. Everything is confidential.",
            }),
        }
        labels = {
            'category': 'What is this about?',
            'subject':  'Subject',
            'body':     'Your message',
        }


class MessageReplyForm(forms.ModelForm):
    class Meta:
        model  = Message
        fields = ['body']
        widgets = {
            'body': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Write your reply…',
            }),
        }
        labels = {'body': ''}


class AssignPsychologistForm(forms.ModelForm):
    """Lets a psychologist claim an open request (or admin assign one)."""
    class Meta:
        model  = HelpRequest
        fields = ['psychologist', 'status']
