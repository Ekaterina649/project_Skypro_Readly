from django.contrib import admin
from django.urls import path, include

from payments.views import CheckoutView, SuccessView, CancelView, stripe_webhook

app_name = "payments"

urlpatterns = [
    path("checkout/", CheckoutView.as_view(), name="checkout"),
    path("success/", SuccessView.as_view(), name="success"),
    path("cancel/", CancelView.as_view(), name="cancel"),
]
urlpatterns += [
    path("webhook/", stripe_webhook, name="stripe_webhook"),
]
