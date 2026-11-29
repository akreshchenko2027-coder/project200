from rest_framework import serializers
from courses.models import Course, Lesson, Enrollment, Quiz, Progress


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["id", "course", "title", "content", "order", "created_at"]
        read_only_fields = ["id", "created_at"]


class CourseSerializer(serializers.ModelSerializer):
    teacher_username = serializers.CharField(source="teacher.username", read_only=True)
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "description",
            "teacher",
            "teacher_username",
            "lessons",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "teacher", "teacher_username", "created_at", "updated_at"]


class EnrollmentSerializer(serializers.ModelSerializer):
    student_username = serializers.CharField(source="student.username", read_only=True)

    class Meta:
        model = Enrollment
        fields = ["id", "student", "student_username", "course", "enrolled_at"]
        read_only_fields = ["id", "student", "student_username", "enrolled_at"]


class QuizSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quiz
        fields = ["id", "lesson", "title", "pass_score"]
        read_only_fields = ["id"]


class ProgressSerializer(serializers.ModelSerializer):
    student_username = serializers.CharField(source="student.username", read_only=True)

    class Meta:
        model = Progress
        fields = ["id", "student", "student_username", "lesson", "is_completed", "completed_at"]
        read_only_fields = ["id", "student", "student_username"]