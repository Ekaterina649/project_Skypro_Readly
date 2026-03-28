from django.urls import path
from blog.views import ArticleListView, ArticleDetailView, ArticleUpdateView, ArticleDeleteView, ArticleCreateView, \
    MyArticlesView, TagCreateView

app_name = "blog"

urlpatterns = [
    path("create/", ArticleCreateView.as_view(), name="article_create"),
    path("", ArticleListView.as_view(), name="article_list"),
    path("my_article_list/", MyArticlesView.as_view(), name="my_article_list"),
    path("tags/create/", TagCreateView.as_view(), name="tag_create"),
    path("<slug:slug>/", ArticleDetailView.as_view(), name="article_detail"),
    path("<slug:slug>/update/", ArticleUpdateView.as_view(), name="article_update"),
    path("<slug:slug>/delete/", ArticleDeleteView.as_view(), name="article_delete"),
]