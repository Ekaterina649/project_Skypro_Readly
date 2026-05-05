from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

from users.views import PhoneTokenObtainPairView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("users/", include("users.urls")),
    path("", include("blog.urls")),
    path("payments/", include("payments.urls")),
    path("api/token/", PhoneTokenObtainPairView.as_view(), name="token_obtain_pair"),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
