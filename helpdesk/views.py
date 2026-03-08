from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from accounts.decorators import student_required, psychologist_required
from .models import HelpRequest, Message, Notification
from .forms import HelpRequestForm, MessageReplyForm


# ── Student views ─────────────────────────────────────────────────────────────

@student_required
def create_request(request):
    form = HelpRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        help_request = form.save(commit=False)
        help_request.student = request.user
        help_request.save()
        messages.success(request, 'Your request has been submitted. A psychologist will get back to you soon.')
        return redirect('helpdesk:my_requests')
    return render(request, 'helpdesk/request_form.html', {'form': form, 'action': 'Submit'})


@student_required
def my_requests(request):
    requests_qs = HelpRequest.objects.filter(student=request.user).prefetch_related('messages')
    return render(request, 'helpdesk/my_requests.html', {'requests': requests_qs})


# ── Psychologist views ────────────────────────────────────────────────────────

@psychologist_required
def inbox(request):
    # Show all open/in-progress requests; psychologist can claim any unassigned one
    open_requests = HelpRequest.objects.filter(
        Q(psychologist=request.user) | Q(psychologist__isnull=True)
    ).exclude(status='closed').prefetch_related('messages')
    return render(request, 'helpdesk/inbox.html', {'requests': open_requests})


@psychologist_required
def claim_request(request, pk):
    help_request = get_object_or_404(HelpRequest, pk=pk, psychologist__isnull=True)
    help_request.psychologist = request.user
    help_request.status = HelpRequest.Status.IN_PROGRESS
    help_request.save()
    messages.success(request, 'You have claimed this request.')
    return redirect('helpdesk:request_detail', pk=pk)


# ── Shared views ──────────────────────────────────────────────────────────────

@login_required
def request_detail(request, pk):
    help_request = get_object_or_404(HelpRequest, pk=pk)

    # Access control: only the student who made it or the assigned psychologist
    user = request.user
    is_owner   = (user == help_request.student)
    is_handler = (user == help_request.psychologist)
    is_psychologist = user.is_psychologist

    if not is_owner and not is_handler and not is_psychologist:
        messages.error(request, 'You do not have access to this request.')
        return redirect('accounts:dashboard')

    thread = help_request.messages.select_related('sender').all()

    # Mark unread messages as read for the current viewer
    help_request.messages.filter(is_read=False).exclude(sender=user).update(is_read=True)

    reply_form = MessageReplyForm()

    if request.method == 'POST':
        if help_request.status == HelpRequest.Status.CLOSED:
            messages.warning(request, 'This request is closed and no longer accepts replies.')
            return redirect('helpdesk:request_detail', pk=pk)

        reply_form = MessageReplyForm(request.POST)
        if reply_form.is_valid():
            msg = reply_form.save(commit=False)
            msg.request = help_request
            msg.sender  = user
            msg.save()

            # Auto-claim if psychologist is replying to an unassigned request
            if is_psychologist and help_request.psychologist is None:
                help_request.psychologist = user
                help_request.status = HelpRequest.Status.IN_PROGRESS
                help_request.save()

            return redirect('helpdesk:request_detail', pk=pk)

    context = {
        'help_request': help_request,
        'thread':       thread,
        'reply_form':   reply_form,
        'is_owner':     is_owner,
        'is_handler':   is_handler or is_psychologist,
    }
    return render(request, 'helpdesk/request_detail.html', context)


@login_required
def close_request(request, pk):
    help_request = get_object_or_404(HelpRequest, pk=pk)
    user = request.user
    if user != help_request.student and user != help_request.psychologist:
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    help_request.status = HelpRequest.Status.CLOSED
    help_request.save()
    messages.success(request, 'Request has been closed.')
    if user.is_student:
        return redirect('helpdesk:my_requests')
    return redirect('helpdesk:inbox')


# ── Notification views ────────────────────────────────────────────────────────

@login_required
@require_POST
def mark_all_read(request):
    """AJAX: mark every unread notification as read for the current user."""
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return JsonResponse({'status': 'ok'})


@login_required
def mark_notification_read(request, pk):
    """Mark a single notification as read and redirect to its link."""
    notif = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notif.is_read = True
    notif.save(update_fields=['is_read'])
    return redirect(notif.link)


# ── History views ─────────────────────────────────────────────────────────────

@student_required
def my_history(request):
    """Closed help requests for the logged-in student."""
    closed = HelpRequest.objects.filter(
        student=request.user, status=HelpRequest.Status.CLOSED
    ).select_related('psychologist').prefetch_related('messages')
    return render(request, 'helpdesk/student_history.html', {
        'requests': closed,
    })


@psychologist_required
def consultation_history(request):
    """All requests assigned to this psychologist with search + filter."""
    from django.db.models import Q as DQ

    qs = HelpRequest.objects.filter(
        psychologist=request.user
    ).select_related('student__student_profile').prefetch_related('messages')

    # ── Filters from GET params ────────────────────────────────────────────────
    category_filter = request.GET.get('category', '')
    status_filter   = request.GET.get('status', '')
    search          = request.GET.get('q', '').strip()

    if category_filter:
        qs = qs.filter(category=category_filter)
    if status_filter:
        qs = qs.filter(status=status_filter)
    if search:
        qs = qs.filter(
            DQ(subject__icontains=search) |
            DQ(student__student_profile__full_name__icontains=search) |
            DQ(student__email__icontains=search)
        )

    context = {
        'requests':        qs,
        'categories':      HelpRequest.Category.choices,
        'statuses':        HelpRequest.Status.choices,
        'category_filter': category_filter,
        'status_filter':   status_filter,
        'search':          search,
    }
    return render(request, 'helpdesk/consultation_history.html', context)
