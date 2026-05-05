import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY


def create_stripe_product(name: str) -> stripe.Product:
    """Создаёт продукт в Stripe."""
    return stripe.Product.create(name=name)


def create_stripe_price(product_id: str, amount: int) -> stripe.Price:
    """Создаёт цену в Stripe. Amount передаём в копейках."""
    return stripe.Price.create(
        product=product_id,
        unit_amount=amount * 100,  # рубли → копейки
        currency="rub",
    )


def create_stripe_session(
    price_id: str, success_url: str, cancel_url: str
) -> stripe.checkout.Session:
    """Создаёт сессию оплаты и возвращает ссылку на оплату."""
    return stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{"price": price_id, "quantity": 1}],
        mode="payment",
        success_url=success_url,
        cancel_url=cancel_url,
    )


def create_payment_session(user, amount: int, success_url: str, cancel_url: str):
    """
    Основная функция — создаёт продукт, цену и сессию в Stripe.
    Возвращает stripe_session_id и payment_url.
    """
    # Создаём продукт
    product = create_stripe_product(name="Подписка Readly")

    # Создаём цену
    price = create_stripe_price(
        product_id=product.id,
        amount=amount,
    )

    # Создаём сессию
    session = create_stripe_session(
        price_id=price.id,
        success_url=success_url,
        cancel_url=cancel_url,
    )

    return session.id, session.url
