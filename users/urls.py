from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.api_views import ProfileAPIView
from users.apps import UsersConfig
from users.forms import UserLoginForm
from users.views import RegisterView, VerifyView, ProfileView

app_name = UsersConfig.name


urlpatterns = [
    path(
        "login/",
        LoginView.as_view(
            template_name="users/login.html",
            authentication_form=UserLoginForm
        ),
        name="login"
    ),
    path("verify/", VerifyView.as_view(), name="verify"),
    path("register/", RegisterView.as_view(), name="register"),
    path("logout/", LogoutView.as_view(next_page="users:login"), name="logout"),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/profile/", ProfileAPIView.as_view(), name="api_profile"),
    path("profile/", ProfileView.as_view(), name="profile"),
    ]