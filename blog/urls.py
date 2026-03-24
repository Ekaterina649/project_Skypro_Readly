
from django.contrib import admin
from django.urls import path, include
from blog.views import ArticleListView, ArticleDetailView

app_name = "blog"

urlpatterns = [
    path("",ArticleListView.as_view(), name="article_list"),
    path("<slug:slug>/", ArticleDetailView.as_view(), name="article_detail"),

]
