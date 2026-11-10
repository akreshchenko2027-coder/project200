from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Course, Lesson
from .serializers import CourseSerializer, LessonSerializer
from .services import get_external_currency_rate, trigger_background_task

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all().prefetch_related('lessons')
    serializer_class = CourseSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['title', 'description']
    ordering_fields = ['id', 'title']

class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.all().select_related('course')
    serializer_class = LessonSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['title', 'content']


class ExternalServiceAPIView(APIView):
    """
    Ендпоїнт для перевірки зовнішнього REST-сервісу з тайм-аутом та кешуванням (Етап 4)
    """
    def get(self, request):
        data, source_type = get_external_currency_rate()
        return Response({
            "source": source_type,
            "data": data
        }, status=status.HTTP_200_OK)

class BackgroundTaskAPIView(APIView):
    """
    Ендпоїнт для запуску фонової задачі без блокування HTTP-відповіді (Етап 4)
    """
    def post(self, request):
        user_email = request.data.get("email", "student@example.com")
        course_title = request.data.get("course", "Python Advanced")
        
        trigger_background_task(user_email, course_title)
        
        return Response({
            "message": "Фонову задачу успішно запущено у фоні! Відповідь надійшла миттєво."
        }, status=status.HTTP_202_ACCEPTED)