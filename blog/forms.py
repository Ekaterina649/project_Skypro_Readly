from django import forms
from blog.models import Article, Tag
from slugify import slugify


class ArticleForm(forms.ModelForm):
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={
            "class": "form-select",
            "size": "5"
        }),
        label="Выбрать теги"
    )

    tags_input = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "python, django, api"
        }),
        label="Или создать новые теги"
    )

    class Meta:
        model = Article
        fields = [
            'title',
            'preview_text',
            'preview_image',
            'full_text',
            'is_paid',
            'tags',
            'is_published'
        ]

    def save(self, commit=True):
        article = super().save(commit=False)

        if commit:
            article.save()

        # сохраняем выбранные теги
        selected_tags = self.cleaned_data.get("tags")
        if selected_tags:
            article.tags.set(selected_tags)
        else:
            article.tags.clear()

        # добавляем новые теги
        tags_str = self.cleaned_data.get("tags_input")
        if tags_str:
            for tag_name in tags_str.split(","):
                tag_name = tag_name.strip()
                if not tag_name:
                    continue

                tag, _ = Tag.objects.get_or_create(
                    name=tag_name,
                    defaults={"slug": slugify(tag_name)}
                )
                article.tags.add(tag)

        return article

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxInput) and not isinstance(field.widget,
                                                                                    forms.CheckboxSelectMultiple):
                field.widget.attrs["class"] = "form-control"

        # при редактировании показываем текущие теги
        if self.instance.pk:
            self.fields["tags"].initial = self.instance.tags.all()
            self.fields["tags_input"].initial = ", ".join(
                tag.name for tag in self.instance.tags.all()
            )


class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ["name"]

    def save(self, commit=True):
        tag = super().save(commit=False)
        tag.slug = slugify(tag.name)

        if commit:
            tag.save()

        return tag