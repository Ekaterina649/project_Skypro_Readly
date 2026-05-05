from django.contrib import admin

from payments.models import Subscription, Payment

admin.site.register(Subscription)
admin.site.register(Payment)
