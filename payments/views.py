import stripe
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.views import View
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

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

        if (
            hasattr(request.user, "subscription")
            and request.user.subscription.is_active
        ):
            return redirect("blog:article_list")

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


class SuccessView(LoginRequiredMixin, View):
    """Страница успешной оплаты (ТОЛЬКО UI)."""

    def get(self, request):
        return render(request, "payments/success.html")


class CancelView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, "payments/cancel.html")


@csrf_exempt
def stripe_webhook(request):
    payload = request.body

    try:
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")

        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except Exception:
        return HttpResponse(status=400)

    # главное событие
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]

        stripe_session_id = session["id"]

        try:
            payment = Payment.objects.get(stripe_session_id=stripe_session_id)
        except Payment.DoesNotExist:
            return HttpResponse(status=404)

        payment.status = Payment.Status.SUCCESS
        payment.save()

        from django.utils import timezone

        Subscription.objects.update_or_create(
            user=payment.user,
            defaults={
                "is_active": True,
                "activated_at": timezone.now(),
            },
        )

    return HttpResponse(status=200)
