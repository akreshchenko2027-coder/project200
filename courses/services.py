import time
import threading
import requests
from django.core.cache import cache

# --- 1. Зовнішній REST-сервіс з тайм-аутом, обробкою помилок та кешуванням ---
def get_external_currency_rate():
    cache_key = 'external_currency_rate_cache'
    cached_data = cache.get(cache_key)
    
    if cached_data:
        return cached_data, "From Cache (Кешовано)"

    url = "https://open.er-api.com/v6/latest/USD"
    try:
        # Виклик з тайм-аутом 3 секунди
        response = requests.get(url, timeout=3.0)
        response.raise_for_status()
        data = response.json()
        
        # Кешуємо результат на 15 хвилин (900 секунд)
        cache.set(cache_key, data, timeout=900)
        return data, "Fresh Data (Зовнішній запит)"
        
    except requests.exceptions.Timeout:
        return {"error": "External service timed out (Перевищено тайм-аут)."}, "Timeout Error"
    except requests.exceptions.RequestException as e:
        return {"error": f"Network error occurred: {str(e)}"}, "Network Error"


# --- 2. Фонове опрацювання задачі (без зовнішнього брокера) ---
def background_heavy_task(user_email, course_title):
    """
    Тривала операція (наприклад, генерація звітів чи розсилка),
    яка виконується у фоновому потоці і не блокує HTTP-відповідь.
    """
    print(f"\n[BACKGROUND] Старт фонової задачі для {user_email} по курсу '{course_title}'...")
    time.sleep(4)  # Симуляція довгої операції
    print(f"[BACKGROUND] Задача успішно виконана! Матеріали надіслано на {user_email}.\n")

def trigger_background_task(user_email, course_title):
    thread = threading.Thread(
        target=background_heavy_task, 
        args=(user_email, course_title)
    )
    thread.daemon = True
    thread.start()