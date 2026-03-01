from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import get_user_model
from .models import StudentProfile, PsychologistProfile

User = get_user_model()


# ─── Registration ────────────────────────────────────────────────────────────

class StudentRegistrationForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )
    full_name = forms.CharField(max_length=150, label='Full Name')
    student_number = forms.CharField(max_length=50, label='Student Number', required=False)
    department = forms.CharField(max_length=100, label='Department', required=False)

    class Meta:
        model = User
        fields = ['email']

    def clean_email(self):
        email = self.cleaned_data.get('email').lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.STUDENT
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                full_name=self.cleaned_data['full_name'],
                student_number=self.cleaned_data.get('student_number', ''),
                department=self.cleaned_data.get('department', ''),
            )
        return user


class PsychologistRegistrationForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )
    full_name = forms.CharField(max_length=150, label='Full Name')
    specializations = forms.CharField(
        max_length=255,
        required=False,
        label='Specializations',
        help_text='Comma-separated, e.g. anxiety, academic stress',
    )
    office_location = forms.CharField(max_length=150, required=False, label='Office Location')

    class Meta:
        model = User
        fields = ['email']

    def clean_email(self):
        email = self.cleaned_data.get('email').lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.PSYCHOLOGIST
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            PsychologistProfile.objects.create(
                user=user,
                full_name=self.cleaned_data['full_name'],
                specializations=self.cleaned_data.get('specializations', ''),
                office_location=self.cleaned_data.get('office_location', ''),
            )
        return user


# ─── Login ───────────────────────────────────────────────────────────────────

class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'autofocus': True, 'autocomplete': 'email'}),
    )

    class Meta:
        model = User
        fields = ['username', 'password']


# ─── Profile Edit ─────────────────────────────────────────────────────────────

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['full_name', 'student_number', 'department', 'phone', 'bio', 'avatar']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }


class PsychologistProfileForm(forms.ModelForm):
    class Meta:
        model = PsychologistProfile
        fields = [
            'full_name', 'phone', 'bio', 'specializations',
            'office_location', 'is_accepting_requests', 'avatar',
        ]
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
            'specializations': forms.TextInput(
                attrs={'placeholder': 'anxiety, academic stress, tutoring'}
            ),
        }
