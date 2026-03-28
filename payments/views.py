from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.views import View
from django.conf import settings

from payments.models import Payment, Subscription
from payments.services import create_payment_session


class CheckoutView(LoginRequiredMixin, View):
    """Страница оплаты подписки."""

    def get(self, request):
        # Проверяем — вдруг подписка уже есть
        if (
            hasattr(request.user, "subscription")
            and request.user.subscription.is_active
        ):
            return redirect("blog:article_list")

        return render(
            request,
            "payments/checkout.html",
            {
                "price": settings.SUBSCRIPTION_PRICE,
            },
        )

    def post(self, request):
        amount = int(settings.SUBSCRIPTION_PRICE)

        success_url = request.build_absolute_uri("/payments/success/")
        cancel_url = request.build_absolute_uri("/payments/cancel/")

        # Создаём сессию в Stripe
        stripe_session_id, payment_url = create_payment_session(
            user=request.user,
            amount=amount,
            success_url=success_url,
            cancel_url=cancel_url,
        )

        # Сохраняем платёж в нашей БД
        Payment.objects.create(
            user=request.user,
            stripe_session_id=stripe_session_id,
            amount=amount,
            status=Payment.Status.PENDING,
        )

        # Перенаправляем на страницу оплаты Stripe
        return redirect(payment_url)


class SuccessView(View):
    """Страница успешной оплаты."""

    def get(self, request):
        # Находим последний платёж пользователя
        payment = Payment.objects.filter(
            user=request.user,
            status=Payment.Status.PENDING,
        ).last()

        if payment:
            # Меняем статус платежа
            payment.status = Payment.Status.SUCCESS
            payment.save()

            # Активируем подписку
            from django.utils import timezone

            Subscription.objects.update_or_create(
                user=request.user,
                defaults={
                    "is_active": True,
                    "activated_at": timezone.now(),
                },
            )

        return render(request, "payments/success.html")


class CancelView(View):
    """Страница отменённой оплаты."""

    def get(self, request):
        # Находим последний платёж и помечаем как failed
        payment = Payment.objects.filter(
            user=request.user,
            status=Payment.Status.PENDING,
        ).last()

        if payment:
            payment.status = Payment.Status.FAILED
            payment.save()

        return render(request, "payments/cancel.html")
