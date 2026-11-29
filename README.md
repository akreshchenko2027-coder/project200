# Платформа онлайн-навчання (Online Learning Platform)

Проєкт розроблено в рамках дисципліни «Розробка клієнт-серверних застосунків» (Етапи 1–6).

## Стек технологій
- **Python 3.11+**
- **Django 5.0+**
- **Django REST Framework**

## Запуск проєкту локально

1. Клонувати репозиторій:
```bash
git clone https://github.com/akreshchenko2027-coder/artemkreshchenko.git
cd artemkreshchenko
```

## Етап 6. Авторизація та захист від типових атак

### Реалізований функціонал
- **RBAC та перевірка власності ресурсів (courses/permissions.py):** розподіл прав між ролями dmin, 	eacher та student, перевірка доступу на рівні об'єктів (has_object_permission) та коректне розмежування 401 Unauthorized і 403 Forbidden.
- **Захист від типових атак:** для API використовується JWT (SimpleJWT) у заголовку Authorization: Bearer (без сесійних cookie, що виключає класичний CSRF для API-запитів, при збереженні CsrfViewMiddleware для сесій/адмінки); захист від ін'єкцій та XSS забезпечується ORM і валідацією серіалізаторів DRF.
- **CORS, заголовки безпеки та HTTPS (core/settings.py):** підключено django-cors-headers із CORS_ALLOWED_ORIGINS, налаштовано захисні заголовки відповіді та параметри готовності до HTTPS/HSTS через змінні оточення.

### Змінні оточення (Етап 6)
```env
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173
DJANGO_ENABLE_HTTPS=False
DJANGO_SECURE_SSL_REDIRECT=False
DJANGO_SECURE_HSTS_SECONDS=31536000
```
