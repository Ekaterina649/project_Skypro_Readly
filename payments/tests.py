from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch
from users.models import User
from payments.models import Payment, Subscription


class PaymentsTestCase(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            phone_number="+79990000001", password="password1"
        )
        self.user2 = User.objects.create_user(
            phone_number="+79990000002", password="password2"
        )
        self.subscription = Subscription.objects.create(user=self.user2, is_active=True)
        self.client = Client()

    @patch("payments.services.create_payment_session")
    def test_checkout_redirect_if_active_subscription(self, mock_create_session):
        mock_create_session.return_value = ("sess123", "http://stripe.fake")
        self.client.login(phone_number="+79990000002", password="password2")
        url = reverse("payments:checkout")
        response = self.client.get(url)
        self.assertRedirects(
            response, reverse("blog:article_list"), fetch_redirect_response=False
        )

    @patch("payments.views.create_payment_session")
    def test_checkout_creates_payment(self, mock_create_session):
        mock_create_session.return_value = ("sess123", "http://stripe.fake")
        self.client.login(phone_number="+79990000001", password="password1")
        url = reverse("payments:checkout")
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)

        payment = Payment.objects.get(user=self.user1)
        self.assertEqual(payment.stripe_session_id, "sess123")
        self.assertEqual(payment.status, Payment.Status.PENDING)
