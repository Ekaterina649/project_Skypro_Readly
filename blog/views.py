from django.shortcuts import render
from django.views import generic

from blog.models import Article


class ArticleListView(generic.ListView):
    """Cписок всех опубликованных статей"""
    model = Article
    template_name = "blog/article_list.html"
    context_object_name = "article_list"
    queryset = Article.objects.filter(is_published=True)

class ArticleDetailView(generic.DetailView):
    model = Article
    template_name = "blog/article_detail.html"
    context_object_name = "article"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_context_data(self, **kwargs):
        context = super(ArticleDetailView, self).get_context_data(**kwargs)
        user = self.request.user
        article = self.object

        context["has_access"] = (
                not article.is_paid  # бесплатная — всем доступна
                or (user.is_authenticated and hasattr(user, "subscription"))
        )
        return context
