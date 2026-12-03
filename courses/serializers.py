from django.utils import timezone
from rest_framework import serializers
from courses.models import Course, Lesson, Enrollment, Quiz, Progress


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["id", "course", "title", "content", "order", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_title(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Lesson title cannot be blank.")
        return cleaned

    def validate_order(self, value):
        if value < 1:
            raise serializers.ValidationError("Lesson order must be at least 1.")
        return value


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
        read_only_fields = [
            "id",
            "teacher",
            "teacher_username",
            "lessons",
            "created_at",
            "updated_at",
        ]

    def validate_title(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Course title cannot be blank.")
        return cleaned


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

    def validate_pass_score(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError("Pass score must be between 0 and 100.")
        return value


class ProgressSerializer(serializers.ModelSerializer):
    student_username = serializers.CharField(source="student.username", read_only=True)

    class Meta:
        model = Progress
        fields = [
            "id",
            "student",
            "student_username",
            "lesson",
            "is_completed",
            "completed_at",
        ]
        read_only_fields = ["id", "student", "student_username", "completed_at"]

    def validate(self, attrs):
        is_completed = attrs.get(
            "is_completed",
            getattr(self.instance, "is_completed", False),
        )
        if is_completed:
            attrs["completed_at"] = timezone.now()
        else:
            attrs["completed_at"] = None
        return attrs