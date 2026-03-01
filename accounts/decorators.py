from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def student_required(view_func):
    """Allow access only to authenticated students."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.user.is_student:
            messages.error(request, 'Access denied. This page is for students only.')
            return redirect('accounts:dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def psychologist_required(view_func):
    """Allow access only to authenticated psychologists."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.user.is_psychologist:
            messages.error(request, 'Access denied. This page is for psychologists only.')
            return redirect('accounts:dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper
