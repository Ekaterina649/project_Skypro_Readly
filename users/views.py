from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.views import View
from django.views.generic import CreateView, TemplateView

from users.forms import UserRegistrationForm
from users.models import User
from django.contrib import messages

from users.services import create_verification_code, verify_code


from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import PhoneTokenObtainPairSerializer


class PhoneTokenObtainPairView(TokenObtainPairView):
    serializer_class = PhoneTokenObtainPairSerializer


class RegisterView(CreateView):
    template_name = "users/register.html"
    form_class = UserRegistrationForm

    def form_valid(self, form):
        user = form.save()  # уже сохраняет с is_active=False
        self.request.session["phone_number"] = user.phone_number
        create_verification_code(user)
        messages.success(self.request, "Код подтверждения отправлен на ваш телефон.")
        return redirect("users:verify")


class VerifyView(View):
    template_name = "users/verify.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        code = request.POST.get("code")
        phone_number = request.session.get("phone_number")  # ← берём из сессии

        if not phone_number:
            messages.error(request, "Сессия истекла, зарегистрируйтесь снова")
            return redirect("users:register")

        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            messages.error(request, "Пользователь не найден")
            return render(request, self.template_name)

        success, message = verify_code(user, code)

        if success:
            del request.session["phone_number"]  # чистим сессию после успеха
            messages.success(request, "Номер подтверждён! Войдите в аккаунт.")
            return redirect("users:login")
        else:
            messages.error(request, message)
            return render(request, self.template_name)


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "users/profile.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Получаем подписку если есть
        subscription = getattr(user, "subscription", None)

        context["subscription"] = subscription
        return context
