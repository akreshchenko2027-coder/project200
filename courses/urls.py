from django.urls import path, include
from rest_framework.routers import DefaultRouter
from courses.views import (
    CourseViewSet,
    LessonViewSet,
    EnrollmentViewSet,
    QuizViewSet,
    ProgressViewSet,
)

router = DefaultRouter()
router.register(r"courses", CourseViewSet, basename="course")
router.register(r"lessons", LessonViewSet, basename="lesson")
router.register(r"enrollments", EnrollmentViewSet, basename="enrollment")
router.register(r"quizzes", QuizViewSet, basename="quiz")
router.register(r"progress", ProgressViewSet, basename="progress")

urlpatterns = [
    path("", include(router.urls)),
]