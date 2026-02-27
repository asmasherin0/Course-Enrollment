from rest_framework import serializers
from courses.models import Course, Module, Enrollment,Tag,Lesson,LessonProgress

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = '__all__'


class CourseSerializer(serializers.ModelSerializer):

    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tag.objects.all(),
        write_only=True,
        source='tags'
    )

    class Meta:
        model = Course
        fields = '__all__'
        read_only_fields = ['instructor', 'status']



class ModuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Module
        fields = '__all__'



class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = '__all__'


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = '__all__'



# class LessonProgressSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = LessonProgress
#         fields = '__all__'
#         read_only_fields = ['student', 'completed_at']