from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.core.exceptions import PermissionDenied
from django.utils.timezone import now
from django.shortcuts import get_object_or_404
from courses.models import Course, Module, Enrollment, CourseApprovalLog, Tag, Lesson
from .serializers import (
    CourseSerializer,
    ModuleSerializer,
    EnrollmentSerializer,
    TagSerializer,
    LessonSerializer,
)


class CourseAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = Course.objects.filter(status='published')

        tag_id = request.query_params.get('tag')
        if tag_id:
            queryset = queryset.filter(tags__id=tag_id)

        queryset = queryset.order_by('-created_at')

        serializer = CourseSerializer(queryset, many=True)
        return Response(serializer.data)


    def post(self, request):

        if request.user.role != 'instructor':
            raise PermissionDenied("Only instructors can create courses")

        serializer = CourseSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(instructor=request.user, status='draft')
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def put(self, request, pk):

        try:
            course = Course.objects.get(pk=pk)
        except Course.DoesNotExist:
            return Response(
                {"error": "Course not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        if course.status == 'published' and not request.user.is_staff:
            raise PermissionDenied("Published courses cannot be edited")

        serializer = CourseSerializer(course, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SubmitCourseView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        course = Course.objects.get(pk=pk)

        if request.user != course.instructor:
            return Response({"error": "Not your course"}, status=403)

        if course.status != 'draft':
            return Response({"error": "Only draft can be submitted"}, status=400)

        course.status = 'submitted'
        course.save()

        return Response({"message": "Course submitted for review ✅"})


class AdminCourseWorkflowView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        action = request.data.get("action")

        course = get_object_or_404(Course, pk=pk)

        if action == "review":
            if course.status != "submitted":
                return Response(
                    {"error": "Only submitted courses can be reviewed"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            course.status = "under_review"
            course.save()
            return Response({"message": "Course moved to Under Review 🔍"})

        elif action == "approve":
            if course.status != "under_review":
                return Response(
                    {"error": "Only courses under review can be approved"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            course.status = "approved"
            course.save()

            CourseApprovalLog.objects.create(
                course=course,
                approved_by=request.user,
                remarks=request.data.get("remarks", "")
            )

            return Response({"message": "Course approved 🎉"})

        elif action == "publish":
            if course.status != "approved":
                return Response(
                    {"error": "Only approved courses can be published"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            course.status = "published"
            course.save()
            return Response({"message": "Course published 🚀"})

        elif action == "archive":
            if course.status != "published":
                return Response(
                    {"error": "Only published courses can be archived"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            course.status = "archived"
            course.save()
            return Response({"message": "Course archived successfully 📦"})

        return Response(
            {"error": "Invalid action"},
            status=status.HTTP_400_BAD_REQUEST
        )
class ModuleAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        modules = Module.objects.all()
        serializer = ModuleSerializer(modules, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ModuleSerializer(data=request.data)

        if serializer.is_valid():
            course = serializer.validated_data['course']
            user = request.user

            if user != course.instructor:
                raise PermissionDenied("You are not the instructor of this course")

            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def put(self, request, pk):
        try:
            module = Module.objects.get(pk=pk)
        except Module.DoesNotExist:
            return Response(
                {"error": "Module not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        if module.course.status == 'published' and not request.user.is_staff:
            raise PermissionDenied("Cannot edit modules of published course")

        serializer = ModuleSerializer(module, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LessonAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        lessons = Lesson.objects.all()
        serializer = LessonSerializer(lessons, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        if request.user.role != 'instructor':
            raise PermissionDenied("Only instructors can add lessons")

        serializer = LessonSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk):
        try:
            lesson = Lesson.objects.get(pk=pk)
        except Lesson.DoesNotExist:
            return Response(
                {"error": "Lesson not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        if lesson.module.course.status == 'published' and not request.user.is_staff:
            raise PermissionDenied("Cannot edit lessons of published course")

        serializer = LessonSerializer(lesson, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ModuleLessonsAPIView(APIView):

    def get(self, request, module_id):
        lessons = Lesson.objects.filter(
            module_id=module_id
        ).order_by('order')

        serializer = LessonSerializer(lessons, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class EnrollAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        course_id = request.data.get("course")

        if user.role != 'student':
            return Response(
                {"error": "Only students can enroll"},
                status=status.HTTP_403_FORBIDDEN
            )

        if not user.is_verified:
            return Response(
                {"error": "Verify your email first"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            course = Course.objects.get(id=course_id)
        except Course.DoesNotExist:
            return Response(
                {"error": "Course not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        if course.status != 'published':
            return Response(
                {"error": "Course not published"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if Enrollment.objects.filter(user=user, course=course).exists():
            return Response(
                {"error": "Already enrolled"},
                status=status.HTTP_400_BAD_REQUEST
            )

        enrollment = Enrollment.objects.create(user=user, course=course)
        serializer = EnrollmentSerializer(enrollment)

        return Response(serializer.data, status=status.HTTP_201_CREATED)


class TagAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        tags = Tag.objects.all()
        serializer = TagSerializer(tags, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        if not request.user.is_staff:
            raise PermissionDenied("Only admin can create tags")

        serializer = TagSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




# class CompleteLessonView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request, pk):
#         user = request.user

#         if user.role != 'student':
#             return Response({"error": "Only students can complete lessons"}, status=403)

#         lesson = Lesson.objects.get(pk=pk)

#         progress, created = LessonProgress.objects.get_or_create(
#             student=user,
#             lesson=lesson
#         )

#         if progress.completed:
#             return Response({"message": "Lesson already completed ✅"})

#         progress.completed = True
#         progress.completed_at = now()
#         progress.save()

#         return Response({"message": "Lesson marked as completed 🎉"})



# class CourseProgressView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, course_id):
        user = request.user

        if user.role != 'student':
            return Response({"error": "Only students allowed"}, status=403)

        lessons = Lesson.objects.filter(module__course_id=course_id)
        total_lessons = lessons.count()

        completed_lessons = LessonProgress.objects.filter(
            student=user,
            lesson__in=lessons,
            completed=True
        ).count()

        percentage = 0
        if total_lessons > 0:
            percentage = (completed_lessons / total_lessons) * 100

        return Response({
            "course_id": course_id,
            "total_lessons": total_lessons,
            "completed_lessons": completed_lessons,
            "completion_percentage": round(percentage, 2)
        })