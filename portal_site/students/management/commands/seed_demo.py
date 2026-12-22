from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from students.models import Course, Department, Registration, Result, Student


class Command(BaseCommand):
    help = "Create demo data: student DEMO/2026/001, password demo1234"

    def handle(self, *args, **opts):
        dept, _ = Department.objects.get_or_create(name="Computer Science")
        data = [("CSC101", "Introduction to Computer Science", 3, 1), ("MTH101", "Elementary Mathematics I", 3, 1),
                ("PHY101", "General Physics I", 3, 1), ("GST101", "Use of English", 2, 1),
                ("CSC102", "Introduction to Programming", 3, 2), ("MTH102", "Elementary Mathematics II", 3, 2)]
        courses = [Course.objects.get_or_create(code=c, defaults=dict(title=t, units=u, level=100, semester=s, department=dept))[0]
                   for c, t, u, s in data]
        user, made = User.objects.get_or_create(username="demo", defaults=dict(first_name="Ade", last_name="Bola"))
        if made:
            user.set_password("demo1234"); user.save()
        st, _ = Student.objects.get_or_create(user=user, defaults=dict(matric_no="DEMO/2026/001", department=dept, level=100))
        for c, score in zip(courses[4:], (72, 58)):
            Result.objects.get_or_create(student=st, course=c, session="2025/2026", semester=2, defaults=dict(score=score))
        for c, score in zip(courses[:4], (65, 48, 71, 55)):
            Result.objects.get_or_create(student=st, course=c, session="2025/2026", semester=1, defaults=dict(score=score))
        u2, made2 = User.objects.get_or_create(username="demo2", defaults=dict(first_name="Chika", last_name="Obi"))
        if made2:
            u2.set_unusable_password(); u2.save()
        Student.objects.get_or_create(user=u2, defaults=dict(matric_no="DEMO/2026/002", department=dept, level=100, phone="08012345678"))
        self.stdout.write("Second demo student DEMO/2026/002 has no password yet (phone 08012345678): use 'Set your password'.")
        self.stdout.write("Demo ready. Login: DEMO/2026/001 / demo1234")
