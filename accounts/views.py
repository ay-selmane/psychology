from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods

from .forms import (
    StudentRegistrationForm,
    PsychologistRegistrationForm,
    LoginForm,
    StudentProfileForm,
    PsychologistProfileForm,
)
from .models import StudentProfile, PsychologistProfile
from .decorators import student_required, psychologist_required

User = get_user_model()


# ─── Registration ────────────────────────────────────────────────────────────

def register_student(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.student_profile.full_name}! Your account has been created.')
            return redirect('accounts:dashboard')
    else:
        form = StudentRegistrationForm()

    return render(request, 'accounts/register_student.html', {'form': form})


def register_psychologist(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = PsychologistRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, Dr. {user.psychologist_profile.full_name}! Your account has been created.')
            return redirect('accounts:dashboard')
    else:
        form = PsychologistRegistrationForm()

    return render(request, 'accounts/register_psychologist.html', {'form': form})


# ─── Login / Logout ──────────────────────────────────────────────────────────

def user_login(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            # Redirect to next param if present, else dashboard
            next_url = request.GET.get('next', 'accounts:dashboard')
            messages.success(request, 'Logged in successfully.')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid email or password.')
    else:
        form = LoginForm(request)

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')


# ─── Dashboard (role-based redirect) ─────────────────────────────────────────

@login_required
def dashboard(request):
    user = request.user
    if user.is_student:
        try:
            profile = user.student_profile
        except StudentProfile.DoesNotExist:
            messages.error(request, 'Student profile not found. Please contact support.')
            return redirect('accounts:login')
        return render(request, 'dashboard/student_dashboard.html', {'profile': profile})

    elif user.is_psychologist:
        try:
            profile = user.psychologist_profile
        except PsychologistProfile.DoesNotExist:
            messages.error(request, 'Psychologist profile not found. Please contact support.')
            return redirect('accounts:login')

        from helpdesk.models import HelpRequest, Message
        from django.db.models import Count
        all_qs = HelpRequest.objects.filter(psychologist=user)
        total         = all_qs.count()
        total_closed  = all_qs.filter(status=HelpRequest.Status.CLOSED).count()
        total_active  = all_qs.exclude(status=HelpRequest.Status.CLOSED).count()
        total_msgs    = Message.objects.filter(request__psychologist=user).count()
        close_rate    = round(total_closed / total * 100) if total else 0

        by_category = list(
            all_qs.values('category')
                  .annotate(count=Count('id'))
                  .order_by('-count')
        )
        cat_labels = dict(HelpRequest.Category.choices)
        for row in by_category:
            row['label'] = cat_labels.get(row['category'], row['category'])

        return render(request, 'dashboard/psychologist_dashboard.html', {
            'profile':        profile,
            'total':          total,
            'total_closed':   total_closed,
            'total_active':   total_active,
            'total_messages': total_msgs,
            'close_rate':     close_rate,
            'by_category':    by_category,
        })

    # Admin users go to Django admin
    return redirect('/admin/')


# ─── Profile View & Edit ──────────────────────────────────────────────────────

@login_required
def profile(request):
    user = request.user
    if user.is_student:
        return render(request, 'accounts/profile_student.html', {
            'profile': user.student_profile
        })
    elif user.is_psychologist:
        return render(request, 'accounts/profile_psychologist.html', {
            'profile': user.psychologist_profile
        })
    return redirect('/admin/')


@login_required
def edit_profile(request):
    user = request.user

    if user.is_student:
        profile_obj = user.student_profile
        form_class = StudentProfileForm
        template = 'accounts/edit_profile_student.html'
    elif user.is_psychologist:
        profile_obj = user.psychologist_profile
        form_class = PsychologistProfileForm
        template = 'accounts/edit_profile_psychologist.html'
    else:
        return redirect('/admin/')

    if request.method == 'POST':
        form = form_class(request.POST, request.FILES, instance=profile_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
    else:
        form = form_class(instance=profile_obj)

    return render(request, template, {'form': form})


# ─── Public Psychologist Profile ──────────────────────────────────────────────

def public_psychologist_profile(request, pk):
    """Publicly viewable psychologist profile (no login required)."""
    profile_obj = get_object_or_404(PsychologistProfile, pk=pk)
    return render(request, 'accounts/public_psychologist.html', {'profile': profile_obj})
