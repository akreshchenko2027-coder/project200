from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from courses.models import Course, Lesson, Enrollment, Quiz, Progress
from courses.serializers import (
    CourseSerializer,
    LessonSerializer,
    EnrollmentSerializer,
    QuizSerializer,
    ProgressSerializer,
)
from courses.permissions import (
    IsCourseOwnerOrAdminReadOnly,
    IsLessonCourseOwnerOrReadOnly,
    IsEnrollmentOwnerOrCourseTeacherOrAdmin,
    IsQuizCourseOwnerOrAuthenticatedRead,
    IsProgressOwnerOrCourseTeacherOrAdmin,
    is_admin,
    is_teacher,
)


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related("teacher").prefetch_related("lessons").all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated, IsCourseOwnerOrAdminReadOnly]

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)


class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.select_related("course", "course__teacher").all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsLessonCourseOwnerOrReadOnly]


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.select_related("student", "course", "course__teacher").all()
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated, IsEnrollmentOwnerOrCourseTeacherOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if is_admin(user):
            return self.queryset
        if is_teacher(user):
            return self.queryset.filter(course__teacher=user)
        return self.queryset.filter(student=user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


class QuizViewSet(viewsets.ModelViewSet):
    queryset = Quiz.objects.select_related("lesson", "lesson__course", "lesson__course__teacher").all()
    serializer_class = QuizSerializer
    permission_classes = [IsAuthenticated, IsQuizCourseOwnerOrAuthenticatedRead]


class ProgressViewSet(viewsets.ModelViewSet):
    queryset = Progress.objects.select_related("student", "lesson", "lesson__course", "lesson__course__teacher").all()
    serializer_class = ProgressSerializer
    permission_classes = [IsAuthenticated, IsProgressOwnerOrCourseTeacherOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if is_admin(user):
            return self.queryset
        if is_teacher(user):
            return self.queryset.filter(lesson__course__teacher=user)
        return self.queryset.filter(student=user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)