from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.utils import timezone

import datetime
import calendar
import json

from accounts.decorators import student_required, psychologist_required
from helpdesk.models import Notification
from .models import Appointment
from .forms import AppointmentProposalForm, AppointmentScheduleForm


# ── Student views ──────────────────────────────────────────────────────────────

@student_required
def my_appointments(request):
    today = timezone.localdate()
    all_appts = Appointment.objects.filter(student=request.user).select_related(
        'psychologist', 'psychologist__psychologist_profile', 'help_request'
    )
    upcoming = all_appts.filter(date__gte=today).exclude(status=Appointment.Status.CANCELLED)
    past     = all_appts.filter(date__lt=today) | all_appts.filter(status=Appointment.Status.CANCELLED)
    past     = past.distinct().order_by('-date', '-time')
    return render(request, 'appointments/my_appointments.html', {
        'upcoming': upcoming,
        'past': past,
    })


@student_required
def propose_appointment(request, psychologist_pk):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    psychologist = get_object_or_404(User, pk=psychologist_pk, role='psychologist')

    form = AppointmentProposalForm(request.user, request.POST or None)
    # Pre-select the psychologist
    if request.method == 'GET':
        form.fields['psychologist'].initial = psychologist

    if request.method == 'POST' and form.is_valid():
        appt = form.save(commit=False)
        appt.student      = request.user
        appt.initiated_by = Appointment.InitiatedBy.STUDENT
        appt.status       = Appointment.Status.PENDING
        appt.save()
        student_name = request.user.student_profile.full_name or request.user.email
        Notification.objects.create(
            recipient=appt.psychologist,
            verb=f"New appointment request from {student_name} for {appt.date}",
            link=reverse('appointments:calendar'),
        )
        messages.success(request, 'Appointment request sent!')
        return redirect('appointments:my_appointments')

    return render(request, 'appointments/propose_appointment.html', {
        'form': form,
        'psychologist': psychologist,
    })


@student_required
@require_POST
def cancel_appointment(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, student=request.user, status=Appointment.Status.PENDING)
    appt.status = Appointment.Status.CANCELLED
    appt.save()
    student_name = request.user.student_profile.full_name or request.user.email
    Notification.objects.create(
        recipient=appt.psychologist,
        verb=f"Appointment on {appt.date} was cancelled by {student_name}",
        link=reverse('appointments:calendar'),
    )
    messages.success(request, 'Appointment cancelled.')
    return redirect('appointments:my_appointments')


# ── Psychologist views ─────────────────────────────────────────────────────────

@psychologist_required
def psychologist_calendar(request):
    from django.contrib.auth import get_user_model
    User = get_user_model()

    today = timezone.localdate()
    month_param = request.GET.get('month')  # e.g. '2026-03'
    if month_param:
        try:
            display_date = datetime.date.fromisoformat(month_param + '-01')
        except ValueError:
            display_date = today.replace(day=1)
    else:
        display_date = today.replace(day=1)

    year  = display_date.year
    month = display_date.month

    # Month navigation
    if month == 1:
        prev_month = datetime.date(year - 1, 12, 1)
    else:
        prev_month = datetime.date(year, month - 1, 1)
    if month == 12:
        next_month = datetime.date(year + 1, 1, 1)
    else:
        next_month = datetime.date(year, month + 1, 1)

    # Appointments in this month (not cancelled)
    month_appts = Appointment.objects.filter(
        psychologist=request.user,
        date__year=year,
        date__month=month,
    ).exclude(status=Appointment.Status.CANCELLED)

    # Build count dict {day_number: count}
    counts = {}
    for appt in month_appts:
        counts[appt.date.day] = counts.get(appt.date.day, 0) + 1

    # Build calendar grid — list of weeks, each week is list of day numbers (0 = empty)
    cal = calendar.monthcalendar(year, month)

    # All students for the schedule form
    students = User.objects.filter(role='student').select_related('student_profile')
    schedule_form = AppointmentScheduleForm()

    return render(request, 'appointments/psychologist_calendar.html', {
        'year': year,
        'month': month,
        'month_name': display_date.strftime('%B %Y'),
        'cal': cal,
        'counts': counts,
        'today': today,
        'prev_month': prev_month.strftime('%Y-%m'),
        'next_month': next_month.strftime('%Y-%m'),
        'students': students,
        'schedule_form': schedule_form,
    })


@psychologist_required
def day_appointments(request, date_str):
    try:
        day = datetime.date.fromisoformat(date_str)
    except ValueError:
        return JsonResponse({'error': 'invalid date'}, status=400)

    appts = Appointment.objects.filter(
        psychologist=request.user, date=day
    ).select_related('student', 'student__student_profile', 'help_request')

    data = []
    for a in appts:
        try:
            name = a.student.student_profile.full_name or a.student.email
        except Exception:
            name = a.student.email
        data.append({
            'id': a.pk,
            'student_name': name,
            'time': a.time.strftime('%H:%M') if a.time else None,
            'status': a.status,
            'note': a.note,
            'help_request_id': a.help_request_id,
        })
    return JsonResponse({'appointments': data})


@psychologist_required
@require_POST
def schedule_appointment(request, student_pk):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    student = get_object_or_404(User, pk=student_pk, role='student')

    form = AppointmentScheduleForm(request.POST)
    if form.is_valid():
        appt = form.save(commit=False)
        appt.psychologist = request.user
        appt.student      = student
        appt.initiated_by = Appointment.InitiatedBy.PSYCHOLOGIST
        appt.status       = Appointment.Status.CONFIRMED

        # Optional help_request linkage from POST body
        hr_pk = request.POST.get('help_request_pk')
        if hr_pk:
            from helpdesk.models import HelpRequest
            try:
                appt.help_request = HelpRequest.objects.get(pk=hr_pk)
            except HelpRequest.DoesNotExist:
                pass
        appt.save()

        try:
            psych_name = request.user.psychologist_profile.full_name or request.user.email
        except Exception:
            psych_name = request.user.email
        Notification.objects.create(
            recipient=student,
            verb=f"Dr. {psych_name} scheduled an appointment with you on {appt.date}",
            link=reverse('appointments:my_appointments'),
        )
        return JsonResponse({'status': 'ok', 'appointment_id': appt.pk})

    return JsonResponse({'status': 'error', 'errors': form.errors}, status=400)


@psychologist_required
@require_POST
def confirm_appointment(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, psychologist=request.user)
    appt.status = Appointment.Status.CONFIRMED
    appt.save()
    try:
        psych_name = request.user.psychologist_profile.full_name or request.user.email
    except Exception:
        psych_name = request.user.email
    Notification.objects.create(
        recipient=appt.student,
        verb=f"Your appointment on {appt.date} has been confirmed by Dr. {psych_name}",
        link=reverse('appointments:my_appointments'),
    )
    return JsonResponse({'status': 'ok'})


@psychologist_required
@require_POST
def cancel_appointment_psychologist(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, psychologist=request.user)
    appt.status = Appointment.Status.CANCELLED
    appt.save()
    try:
        psych_name = request.user.psychologist_profile.full_name or request.user.email
    except Exception:
        psych_name = request.user.email
    Notification.objects.create(
        recipient=appt.student,
        verb=f"Your appointment on {appt.date} was cancelled by Dr. {psych_name}",
        link=reverse('appointments:my_appointments'),
    )
    return JsonResponse({'status': 'ok'})
