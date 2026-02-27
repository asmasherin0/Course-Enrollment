from django.contrib import admin
from .models import Course, Module,Lesson,Enrollment, CourseApprovalLog, Tag


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'status', 'created_at')
    list_filter = ('status', 'category', 'difficulty')
    search_fields = ('title',)

    filter_horizontal = ('tags',)   # 🏷 IMPORTANT (nice UI)


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'enrolled_at')


@admin.register(CourseApprovalLog)
class ApprovalLogAdmin(admin.ModelAdmin):
    list_display = ('course', 'approved_by', 'approved_at')


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'order')
