import random
import requests
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from users.models import PhoneVerification


def generate_code():
    """Генерирует 6-значный код подтверждения."""
    return str(random.randint(100000, 999999))


def send_sms(phone_number, code):
    url = "http://htmlweb.ru/sendsms/api.php"
    params = {
        "send_sms": "",
        "sms_text": f"Ваш код подтверждения Readly: {code}",
        "sms_to": phone_number,
        "api_key": settings.HTMLWEB_API_KEY,
        "json": "",
    }
    response = requests.post(url, data=params)
    print(f"Статус: {response.status_code}")
    print(f"Ответ: {response.text}")
    return response


def create_verification_code(user):
    """Создаёт код подтверждения и отправляет SMS."""

    code = generate_code()

    # Если запись уже существует — обновляем, если нет — создаём
    PhoneVerification.objects.update_or_create(
        user=user,
        defaults={
            "code": code,
            "expired_at": timezone.now() + timedelta(minutes=10),  # код живёт 10 минут
        },
    )

    send_sms(user.phone_number, code)


def verify_code(user, code):
    """Проверяет код подтверждения."""

    try:
        verification = PhoneVerification.objects.get(user=user)
    except PhoneVerification.DoesNotExist:
        return False, "Код не найден"

    if timezone.now() > verification.expired_at:
        verification.delete()
        return False, "Код истёк, запросите новый"

    if verification.code != code:
        return False, "Неверный код"

    # Код верный — активируем пользователя и удаляем запись
    user.is_active = True
    user.save()
    verification.delete()

    return True, "Успешно"
