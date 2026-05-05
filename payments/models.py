from django.db import models
from django.conf import settings


class Subscription(models.Model):
    """Разовая подписка пользователя."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="subscription",
        verbose_name="Пользователь",
    )
    is_active = models.BooleanField(default=False, verbose_name="Активна")
    activated_at = models.DateTimeField(
        blank=True, null=True, verbose_name="Дата активации"
    )

    def __str__(self):
        return f"Подписка {self.user} — {'активна' if self.is_active else 'неактивна'}"

    class Meta:
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"


class Payment(models.Model):
    """Запись о платеже через Stripe."""

    class Status(models.TextChoices):
        PENDING = "pending", "Ожидает оплаты"
        SUCCESS = "success", "Успешно"
        FAILED = "failed", "Ошибка"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="payments",
        verbose_name="Пользователь",
    )
    stripe_session_id = models.CharField(
        max_length=255,
        unique=True,
        verbose_name="Stripe Session ID",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Сумма (руб.)",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Статус",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def __str__(self):
        return f"Платёж {self.user} — {self.status} — {self.amount}₽"

    class Meta:
        verbose_name = "Платёж"
        verbose_name_plural = "Платежи"
        ordering = ["-created_at"]
