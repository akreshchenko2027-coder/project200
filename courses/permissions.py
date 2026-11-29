from rest_framework.permissions import BasePermission, SAFE_METHODS
from users.models import User


def is_admin(user) -> bool:
    return bool(
        user
        and user.is_authenticated
        and (getattr(user, "role", None) == User.Role.ADMIN or user.is_superuser)
    )


def is_teacher(user) -> bool:
    return bool(user and user.is_authenticated and getattr(user, "role", None) == User.Role.TEACHER)


def is_student(user) -> bool:
    return bool(user and user.is_authenticated and getattr(user, "role", None) == User.Role.STUDENT)


class IsAdminOrTeacher(BasePermission):
    """Доступ лише для адміністратора або викладача."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return is_admin(request.user) or is_teacher(request.user)


class IsStudent(BasePermission):
    """Доступ лише для студента (або адміністратора)."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return is_student(request.user) or is_admin(request.user)


class IsCourseOwnerOrAdminReadOnly(BasePermission):
    """
    - Читання (GET, HEAD, OPTIONS): дозволено автентифікованим користувачам.
    - Створення (POST): лише teacher або admin.
    - Зміна/видалення (PUT, PATCH, DELETE): лише автор курсу (obj.teacher) або admin.
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return is_admin(request.user) or is_teacher(request.user)

    def has_object_permission(self, request, view, obj):
        if is_admin(request.user):
            return True
        if request.method in SAFE_METHODS:
            return True
        return getattr(obj, "teacher_id", None) == request.user.id


class IsLessonCourseOwnerOrReadOnly(BasePermission):
    """
    Урок належить курсу (obj.course.teacher).
    Змінювати/видаляти урок може лише викладач цього курсу або admin.
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return is_admin(request.user) or is_teacher(request.user)

    def has_object_permission(self, request, view, obj):
        if is_admin(request.user):
            return True
        course = getattr(obj, "course", None)
        owner_id = getattr(course, "teacher_id", None)
        if request.method in SAFE_METHODS:
            return is_student(request.user) or is_teacher(request.user)
        return owner_id == request.user.id


class IsEnrollmentOwnerOrCourseTeacherOrAdmin(BasePermission):
    """
    Запис на курс (Enrollment):
    - Студент може переглядати/створювати/видаляти лише свій запис (obj.student_id == request.user.id).
    - Викладач може переглядати записи на свій курс.
    - Admin має повний доступ.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if is_admin(request.user):
            return True
        if getattr(obj, "student_id", None) == request.user.id:
            return True
        course = getattr(obj, "course", None)
        return is_teacher(request.user) and getattr(course, "teacher_id", None) == request.user.id


class IsProgressOwnerOrCourseTeacherOrAdmin(BasePermission):
    """
    Прогрес уроку (Progress):
    - Студент працює лише зі своїм прогресом (obj.student_id == request.user.id).
    - Викладач може переглядати прогрес студентів по своєму курсу.
    - Admin має повний доступ.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if is_admin(request.user):
            return True
        if getattr(obj, "student_id", None) == request.user.id:
            return True
        lesson = getattr(obj, "lesson", None)
        course = getattr(lesson, "course", None)
        if request.method in SAFE_METHODS and is_teacher(request.user):
            return getattr(course, "teacher_id", None) == request.user.id
        return False


class IsQuizCourseOwnerOrAuthenticatedRead(BasePermission):
    """
    Тест до уроку (Quiz):
    - Читання: автентифікованим користувачам.
    - Створення/зміна/видалення: лише викладач курсу (obj.lesson.course.teacher) або admin.
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return is_admin(request.user) or is_teacher(request.user)

    def has_object_permission(self, request, view, obj):
        if is_admin(request.user):
            return True
        if request.method in SAFE_METHODS:
            return True
        lesson = getattr(obj, "lesson", None)
        course = getattr(lesson, "course", None)
        return getattr(course, "teacher_id", None) == request.user.id