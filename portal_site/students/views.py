from collections import OrderedDict

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import redirect, render

from .models import Course, Registration, Result, Student


def get_student(request):
    try:
        return request.user.student
    except Student.DoesNotExist:
        raise Http404("This account has no student profile. Ask the admin to create one.")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        matric = request.POST.get("matric_no", "").strip().upper()
        password = request.POST.get("password", "")
        student = Student.objects.filter(matric_no__iexact=matric).select_related("user").first()
        user = authenticate(request, username=student.user.username, password=password) if student else None
        if user:
            login(request, user)
            return redirect("dashboard")
        messages.error(request, "Invalid matric number or password.")
    return render(request, "students/login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


def gpa(results):
    units = sum(r.course.units for r in results)
    pts = sum(r.course.units * r.points for r in results)
    return round(pts / units, 2) if units else 0.0, units


@login_required
def dashboard(request):
    student = get_student(request)
    regs = Registration.objects.filter(student=student, session=settings.CURRENT_SESSION)
    all_results = list(Result.objects.filter(student=student).select_related("course"))
    cgpa, total_units = gpa(all_results)
    return render(request, "students/dashboard.html", {
        "student": student, "reg_count": regs.count(),
        "reg_units": sum(r.course.units for r in regs.select_related("course")),
        "cgpa": cgpa, "total_units": total_units,
        "session": settings.CURRENT_SESSION, "semester": settings.CURRENT_SEMESTER,
    })


@login_required
def register_courses(request):
    student = get_student(request)
    session, sem = settings.CURRENT_SESSION, settings.CURRENT_SEMESTER
    available = Course.objects.filter(department=student.department, level=student.level, semester=sem)
    if request.method == "POST":
        chosen = available.filter(id__in=request.POST.getlist("course"))
        total = sum(c.units for c in chosen)
        if total > settings.MAX_UNITS:
            messages.error(request, f"You selected {total} units. The maximum is {settings.MAX_UNITS}.")
        else:
            Registration.objects.filter(student=student, session=session, semester=sem).delete()
            Registration.objects.bulk_create(
                [Registration(student=student, course=c, session=session, semester=sem) for c in chosen])
            messages.success(request, f"Registration saved: {chosen.count()} courses, {total} units.")
            return redirect("courses")
    registered = set(Registration.objects.filter(student=student, session=session, semester=sem)
                     .values_list("course_id", flat=True))
    return render(request, "students/courses.html", {
        "courses": available, "registered": registered, "session": session,
        "semester": sem, "max_units": settings.MAX_UNITS})


@login_required
def results(request):
    student = get_student(request)
    qs = Result.objects.filter(student=student).select_related("course").order_by("session", "semester", "course__code")
    groups = OrderedDict()
    for r in qs:
        groups.setdefault((r.session, r.semester), []).append(r)
    blocks = []
    for (session, sem), rows in groups.items():
        g, units = gpa(rows)
        blocks.append({"session": session, "semester": sem, "rows": rows, "gpa": g, "units": units})
    cgpa, total = gpa(list(qs))
    return render(request, "students/results.html", {"blocks": blocks, "cgpa": cgpa, "total_units": total, "student": student})


@login_required
def profile(request):
    return render(request, "students/profile.html", {"student": get_student(request)})


def _digits(value):
    return "".join(ch for ch in (value or "") if ch.isdigit())[-10:]


def activate_view(request):
    """First-time members set their own password using matric number + registered phone."""
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        matric = request.POST.get("matric_no", "").strip().upper()
        phone = _digits(request.POST.get("phone", ""))
        p1, p2 = request.POST.get("password1", ""), request.POST.get("password2", "")
        key = f"activate:{matric}"
        tries = cache.get(key, 0)
        if tries >= 5:
            messages.error(request, "Too many attempts. Please try again in one hour or contact the admin.")
            return render(request, "students/activate.html")
        student = Student.objects.filter(matric_no__iexact=matric).select_related("user").first()
        verified = bool(student and phone and len(phone) >= 10 and _digits(student.phone) == phone
                        and not student.user.has_usable_password())
        if not verified:
            cache.set(key, tries + 1, 3600)
            messages.error(request, "We could not verify these details, or the password is already set. "
                                    "If you forgot your password, contact the admin.")
        elif p1 != p2:
            messages.error(request, "The two passwords do not match.")
        else:
            try:
                validate_password(p1, student.user)
            except ValidationError as e:
                for err in e.messages:
                    messages.error(request, err)
            else:
                student.user.set_password(p1)
                student.user.save()
                cache.delete(key)
                messages.success(request, "Password set. You can now log in.")
                return redirect("login")
    return render(request, "students/activate.html")
