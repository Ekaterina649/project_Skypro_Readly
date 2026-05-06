from django.urls import path

from blog.api_views import (
    MyArticlesAPIView,
    ArticleListCreateAPIView,
    ArticleRetrieveUpdateDestroyAPIView,
)
from blog.views import (
    ArticleListView,
    ArticleDetailView,
    ArticleUpdateView,
    ArticleDeleteView,
    ArticleCreateView,
    MyArticlesView,
    TagCreateView,
    ServicesView,
    ContactsView,
)

app_name = "blog"

urlpatterns = [
    path("api/my-articles/", MyArticlesAPIView.as_view(), name="my_articles_api"),
    path("create/", ArticleCreateView.as_view(), name="article_create"),
    path("", ArticleListView.as_view(), name="article_list"),
    path("services/", ServicesView.as_view(), name="services"),
    path("contacts/", ContactsView.as_view(), name="contacts"),
    path("my_article_list/", MyArticlesView.as_view(), name="my_article_list"),
    path("tags/create/", TagCreateView.as_view(), name="tag_create"),
    path("<slug:slug>/", ArticleDetailView.as_view(), name="article_detail"),
    path("<slug:slug>/update/", ArticleUpdateView.as_view(), name="article_update"),
    path("<slug:slug>/delete/", ArticleDeleteView.as_view(), name="article_delete"),
]
urlpatterns += [
    path(
        "api/articles/",
        ArticleListCreateAPIView.as_view(),
        name="article_list_create_api",
    ),
    path(
        "api/articles/<slug:slug>/",
        ArticleRetrieveUpdateDestroyAPIView.as_view(),
        name="article_detail_api",
    ),
]
