from functools import wraps

from django.shortcuts import redirect

from .models import Student


def profile_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        student=Student.objects.filter(user=request.user).first()
        if student is None or not student.phone:
            return redirect("complete_profile")
        request.student=student
        return view(request, *args, **kwargs)
    return wrapper