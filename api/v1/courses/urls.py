from django.urls import path
from .views import (
    AdminCourseWorkflowView,
    CourseAPIView,
    SubmitCourseView,
    LessonAPIView,
    ModuleAPIView,
    ModuleLessonsAPIView,
    EnrollAPIView,
    TagAPIView,
    # CompleteLessonView, CourseProgressView
)

urlpatterns = [

    path('courses/', CourseAPIView.as_view(), name='course-list-create'),
    path('courses/<int:pk>/', CourseAPIView.as_view(), name='course-update'),

    path('<int:pk>/submit/', SubmitCourseView.as_view()),
    path('courses/<int:pk>/workflow/', AdminCourseWorkflowView.as_view()),

    path('modules/', ModuleAPIView.as_view(), name='module-list-create'),
    path('modules/<int:pk>/', ModuleAPIView.as_view(), name='module-update'),

    path('lessons/', LessonAPIView.as_view(), name='lesson-list-create'),
    path('lessons/<int:pk>/', LessonAPIView.as_view(), name='lesson-update'),

    path('modules/<int:module_id>/lessons/', ModuleLessonsAPIView.as_view(), name='module-lessons'),

    path('enroll/', EnrollAPIView.as_view(), name='enroll-course'),
    path('tags/', TagAPIView.as_view(), name='tag-list-create'),


    # path('lessons/<int:pk>/complete/', CompleteLessonView.as_view()),
    # path('courses/<int:course_id>/progress/', CourseProgressView.as_view()),
]

