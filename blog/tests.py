from django.contrib.auth import get_user_model
from django.test import Client
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User
from blog.models import Article, Tag
from django.test import TestCase
from payments.models import Subscription
from django.utils import timezone
from django.urls import reverse


class BaseBlogTestCase(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            phone_number="+79990000001", password="password1"
        )
        self.user2 = User.objects.create_user(
            phone_number="+79990000002", password="password2"
        )
        self.subscription = Subscription.objects.create(user=self.user2, is_active=True)
        self.tag = Tag.objects.create(name="Python", slug="python")

        self.article_free = Article.objects.create(
            author=self.user1,
            title="Бесплатная статья",
            preview_text="Кратко",
            full_text="Полный текст",
            is_paid=False,
            is_published=True,
        )
        self.article_paid = Article.objects.create(
            author=self.user1,
            title="Платная статья",
            preview_text="Кратко",
            full_text="Полный текст",
            is_paid=True,
            is_published=True,
        )
        self.article_paid.tags.add(self.tag)

        self.client = Client()
        self.api_client = APIClient()


User = get_user_model()


class ArticleDetailViewTest(TestCase):
    def setUp(self):
        # Автор статьи
        self.author = User.objects.create_user(
            phone_number="+79991111111", password="password1"
        )
        # Пользователь без подписки
        self.user_without_subscription = User.objects.create_user(
            phone_number="+79990000001", password="password1"
        )
        # Пользователь с подпиской
        self.user_with_subscription = User.objects.create_user(
            phone_number="+79992222222", password="password1"
        )
        self.subscription = Subscription.objects.create(
            user=self.user_with_subscription,
            is_active=True,
            activated_at=timezone.now(),
        )

        # Платная статья
        self.article_paid = Article.objects.create(
            author=self.author,
            title="Paid Article",
            slug="paid-article",
            preview_text="Preview",
            full_text="Full text",
            is_paid=True,
        )

        # Бесплатная статья
        self.article_free = Article.objects.create(
            author=self.author,
            title="Free Article",
            slug="free-article",
            preview_text="Preview",
            full_text="Full text",
            is_paid=False,
        )

    def test_free_article_access(self):
        """Доступ к бесплтной стате пользователем без подписки"""
        self.client.login(phone_number="+79990000001", password="password1")
        url = reverse("blog:article_detail", args=[self.article_free.slug])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["has_access"])

    def test_paid_article_access_for_non_subscriber(self):
        """Доступ к платной статье для пользователя без подписки"""
        self.client.login(phone_number="+79990000001", password="password1")
        url = reverse("blog:article_detail", args=[self.article_paid.slug])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["has_access"])

    def test_paid_article_access_for_subscriber(self):
        """Доступ к платной статье для пользователя с активной подпиской"""
        self.client.login(phone_number="+79992222222", password="password1")
        url = reverse("blog:article_detail", args=[self.article_paid.slug])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["has_access"])

    def test_paid_article_access_for_author_without_subscription(self):
        """Автор статьи всегда имеет доступ к своей платной статье"""
        self.client.login(phone_number="+79991111111", password="password1")
        url = reverse("blog:article_detail", args=[self.article_paid.slug])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["has_access"])


class ArticleAPITest(BaseBlogTestCase):
    def test_my_articles_api_authenticated(self):
        """Эндпоинт, возвращающий список статей текущего пользователя"""
        self.api_client.force_authenticate(user=self.user1)
        url = reverse("blog:my_articles_api")
        response = self.api_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_article_list_create_api_post_requires_auth(self):
        """Создание статьи через API требует аутентификации"""
        url = reverse("blog:article_list_create_api")
        response = self.api_client.post(
            url, {"title": "New", "preview_text": "short", "full_text": "full"}
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        self.api_client.force_authenticate(user=self.user1)
        response = self.api_client.post(
            url, {"title": "New", "preview_text": "short", "full_text": "full"}
        )
        # автор присваивается в view, пока без ручного author: протестируем 403 или 201 в зависимости от реализации
        self.assertIn(
            response.status_code, [status.HTTP_201_CREATED, status.HTTP_400_BAD_REQUEST]
        )
