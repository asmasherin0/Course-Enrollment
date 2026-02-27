from django.db import models
from django.conf import settings


class Tag(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name




class Course(models.Model):

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()

    instructor = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="courses"
    )

    category = models.CharField(max_length=100, blank=True)
    difficulty = models.CharField(max_length=50, blank=True)
    tags = models.ManyToManyField(Tag, blank=True)   

    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='draft')

    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.title


class Module(models.Model):
    course = models.ForeignKey(Course,on_delete=models.CASCADE,related_name="modules")
    title = models.CharField(max_length=200)
    content = models.TextField()

    order = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.order}. {self.title}"


class Enrollment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'course')

    def __str__(self):
        return f"{self.user} → {self.course}"


class CourseApprovalLog(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True)
    remarks = models.TextField(blank=True)
    approved_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.course} approved by {self.approved_by}"



class Lesson(models.Model):
    module = models.ForeignKey(Module,on_delete=models.CASCADE,related_name="lessons")

    title = models.CharField(max_length=200)
    content = models.TextField()

    order = models.PositiveIntegerField(default=1)   

    def __str__(self):
        return f"{self.order}. {self.title}"


class LessonProgress(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE
    )
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'lesson')

    def __str__(self):
        return f"{self.student} → {self.lesson} ({self.completed})"