from django.contrib.auth.models import User
from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=120)

    def __str__(self):
        return self.name


class Course(models.Model):
    SEMESTERS = [(1, "First"), (2, "Second")]
    code = models.CharField(max_length=15, unique=True)
    title = models.CharField(max_length=150)
    units = models.PositiveSmallIntegerField(default=2)
    level = models.PositiveSmallIntegerField(default=100)
    semester = models.PositiveSmallIntegerField(choices=SEMESTERS, default=1)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.code} - {self.title}"


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    matric_no = models.CharField(max_length=30, unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    level = models.PositiveSmallIntegerField(default=100)
    phone = models.CharField(max_length=20, blank=True)

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username

    def __str__(self):
        return f"{self.full_name} ({self.matric_no})"


class Registration(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    session = models.CharField(max_length=9)
    semester = models.PositiveSmallIntegerField(choices=Course.SEMESTERS)

    class Meta:
        unique_together = ("student", "course", "session")


class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    session = models.CharField(max_length=9)
    semester = models.PositiveSmallIntegerField(choices=Course.SEMESTERS)
    score = models.PositiveSmallIntegerField()

    class Meta:
        unique_together = ("student", "course", "session")

    @property
    def grade(self):
        s = self.score
        for cut, g in ((70, "A"), (60, "B"), (50, "C"), (45, "D"), (40, "E")):
            if s >= cut:
                return g
        return "F"

    @property
    def points(self):
        return {"A": 5, "B": 4, "C": 3, "D": 2, "E": 1, "F": 0}[self.grade]
