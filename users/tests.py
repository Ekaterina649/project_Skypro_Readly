from unittest.mock import patch

from django.test import TestCase, Client
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User, PhoneVerification
from users.services import verify_code, create_verification_code


class UsersTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone_number="+79990000001", password="password1", is_active=False
        )
        self.client = Client()
        self.api_client = APIClient()

    def test_user_registration_inactive(self):
        """После создания пользователя он находится в неактивном состоянии"""
        self.assertFalse(self.user.is_active)

    @patch("users.services.send_sms")
    def test_verification_code_flow(self, mock_sms):
        """Проверка полного процесса верификации кода"""

        mock_sms.return_value = True
        create_verification_code(
            self.user
        )  # Вызываем функцию создания кода для пользователя
        verification = PhoneVerification.objects.get(
            user=self.user
        )  # Проверяем, что объект верификации создался
        self.assertEqual(
            len(verification.code), 6
        )  # Убеждаемся, что код состоит из 6 символов

        # правильный код
        success, msg = verify_code(self.user, verification.code)
        self.assertTrue(success)

        self.user.refresh_from_db()  # Обновляем пользователя из базы данных
        self.assertTrue(
            self.user.is_active
        )  # Проверяем, что пользователь стал активным
        self.assertFalse(
            PhoneVerification.objects.filter(user=self.user).exists()
        )  # Проверяем, что запись верификации удалена (или деактивирована)

        # неправильный код
        self.user.is_active = False  # Сбрасываем пользователя в неактивное состояние
        self.user.save()
        create_verification_code(self.user)  # Создаем новый код верификации
        success, msg = verify_code(
            self.user, "000000"
        )  # Пытаемся верифицироваться с неправильным кодом "000000"
        self.assertFalse(success)  # Проверяем, что верификация не удалась

    def test_profile_api_requires_auth(self):
        """Доступ к API профиля пользователя требует аутентификации"""
        url = reverse("users:api_profile")
        response = self.api_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        self.api_client.force_authenticate(user=self.user)
        response = self.api_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["phone_number"], self.user.phone_number)
