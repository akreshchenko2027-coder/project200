from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CourseViewSet, LessonViewSet, ExternalServiceAPIView, BackgroundTaskAPIView

router = DefaultRouter()
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'lessons', LessonViewSet, basename='lesson')

urlpatterns = [

    path('external-currency/', ExternalServiceAPIView.as_view(), name='external-currency'),
    path('trigger-task/', BackgroundTaskAPIView.as_view(), name='trigger-task'),
    
    path('', include(router.urls)),
]