import datetime
from django import forms
from .models import Appointment


class AppointmentProposalForm(forms.ModelForm):
    """Used by students to propose an appointment with a psychologist."""

    class Meta:
        model  = Appointment
        fields = ['psychologist', 'date', 'time', 'note', 'help_request']

    def __init__(self, student, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from django.contrib.auth import get_user_model
        from helpdesk.models import HelpRequest
        User = get_user_model()

        today = datetime.date.today()
        max_date = today + datetime.timedelta(days=30)

        self.fields['psychologist'].queryset = User.objects.filter(role='psychologist').select_related('psychologist_profile')
        self.fields['psychologist'].label_from_instance = lambda u: (
            f"Dr. {u.psychologist_profile.full_name}" if hasattr(u, 'psychologist_profile') and u.psychologist_profile.full_name
            else u.email
        )

        self.fields['date'] = forms.DateField(
            widget=forms.DateInput(attrs={
                'type': 'date',
                'min': today.isoformat(),
                'max': max_date.isoformat(),
                'class': 'form-control',
            }),
            label='Preferred Date',
        )

        self.fields['time'] = forms.TimeField(
            required=False,
            widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            label='Preferred Time (optional)',
        )

        self.fields['note'].widget = forms.Textarea(attrs={'rows': 3, 'class': 'form-control'})
        self.fields['note'].required = False
        self.fields['note'].label = 'Note (optional)'

        self.fields['help_request'].queryset = HelpRequest.objects.filter(
            student=student,
        ).exclude(status='closed')
        self.fields['help_request'].required = False
        self.fields['help_request'].label = 'Linked Request (optional)'
        self.fields['help_request'].empty_label = '— None —'


class AppointmentScheduleForm(forms.ModelForm):
    """Used by psychologists to schedule an appointment directly (status=CONFIRMED)."""

    class Meta:
        model  = Appointment
        fields = ['date', 'time', 'note']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today = datetime.date.today()

        self.fields['date'] = forms.DateField(
            widget=forms.DateInput(attrs={
                'type': 'date',
                'min': today.isoformat(),
                'class': 'form-control',
            }),
            label='Date',
        )

        self.fields['time'] = forms.TimeField(
            required=False,
            widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            label='Time (optional)',
        )

        self.fields['note'].widget = forms.Textarea(attrs={'rows': 3, 'class': 'form-control'})
        self.fields['note'].required = False
        self.fields['note'].label = 'Note (optional)'
