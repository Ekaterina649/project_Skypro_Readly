from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse, reverse_lazy
from django.views import generic
from rest_framework.exceptions import PermissionDenied

from blog.forms import ArticleForm, TagForm
from blog.models import Article, Tag


class ArticleListView(generic.ListView):
    """Cписок всех опубликованных статей"""

    model = Article
    template_name = "blog/article_list.html"
    context_object_name = "article_list"
    queryset = Article.objects.filter(is_published=True)

    def get_queryset(self):
        queryset = super().get_queryset()
        search_query = self.request.GET.get("q", "").strip()
        if search_query:
            queryset = queryset.filter(title__icontains=search_query)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "").strip()
        return context


class ServicesView(generic.TemplateView):
    template_name = "blog/services.html"


class ContactsView(generic.TemplateView):
    template_name = "blog/contacts.html"


class ArticleDetailView(generic.DetailView):
    model = Article
    template_name = "blog/article_detail.html"
    context_object_name = "article"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        user = self.request.user
        article = self.object

        has_access = False

        # бесплатная статья — доступ всем
        if not article.is_paid:
            has_access = True

        # если пользователь авторизован
        elif user.is_authenticated:
            # автор всегда имеет доступ
            if article.author == user:
                has_access = True

            # если есть активная подписка
            elif hasattr(user, "subscription") and user.subscription.is_active:
                has_access = True

        context["has_access"] = has_access
        return context

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)

        if self.request.user != obj.author:
            obj.views_count += 1
            obj.save(update_fields=["views_count"])

        return obj


class ArticleCreateView(LoginRequiredMixin, generic.CreateView):
    model = Article
    template_name = "blog/article_create.html"
    context_object_name = "article"
    form_class = ArticleForm
    success_url = reverse_lazy("blog:article_list")

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class ArticleUpdateView(LoginRequiredMixin, generic.UpdateView):
    model = Article
    template_name = "blog/article_update.html"
    form_class = ArticleForm

    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if obj.author != request.user:
            raise PermissionDenied("Вы не автор статьи")
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse("blog:article_detail", kwargs={"slug": self.object.slug})


class ArticleDeleteView(LoginRequiredMixin, generic.DeleteView):
    model = Article
    template_name = "blog/post_confirm_delete.html"
    success_url = reverse_lazy("blog:article_list")

    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if obj.author != request.user:
            raise PermissionDenied("Вы не автор статьи")
        return super().dispatch(request, *args, **kwargs)


class MyArticlesView(LoginRequiredMixin, generic.ListView):
    model = Article
    template_name = "blog/my_article_list.html"
    context_object_name = "my_article_list"

    def get_queryset(self):
        return Article.objects.filter(author=self.request.user)


class TagCreateView(LoginRequiredMixin, generic.CreateView):
    model = Tag
    form_class = TagForm
    template_name = "blog/tag_create.html"
    success_url = reverse_lazy("blog:article_list")
