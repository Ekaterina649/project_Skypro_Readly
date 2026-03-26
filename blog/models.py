from django.db import models
from django.conf import settings
from slugify import slugify


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Название")
    slug = models.SlugField(max_length=50, unique=True, verbose_name="Slug")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"


class Article(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="articles",
        verbose_name="Автор",
    )
    title = models.CharField(max_length=255, verbose_name="Заголовок")
    slug = models.SlugField(max_length=255, unique=True, verbose_name="Slug")

    # Превью — видят все
    preview_text = models.TextField(verbose_name="Превью (краткое описание)")
    preview_image = models.ImageField(
        upload_to="articles/previews/",
        blank=True,
        null=True,
        verbose_name="Превью-изображение",
    )

    # Полный текст — только подписчики
    full_text = models.TextField(verbose_name="Полный текст статьи")

    is_paid = models.BooleanField(
        default=False,
        verbose_name="Платная статья",
        help_text="Если True — полный текст доступен только подписчикам",
    )
    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name="articles",
        verbose_name="Теги",
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    is_published = models.BooleanField(default=False, verbose_name="Опубликована")
    views_count = models.PositiveIntegerField(default=0, verbose_name="Просмотры")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Статья"
        verbose_name_plural = "Статьи"
        ordering = ["-created_at"]

