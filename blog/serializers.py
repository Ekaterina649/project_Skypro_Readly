from rest_framework import serializers
from blog.models import Article


class ArticleSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField(read_only=True)
    full_text = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = "__all__"

    def get_full_text(self, obj):
        request = self.context.get("request")

        # бесплатная статья
        if not obj.is_paid:
            return obj.full_text

        # не авторизован
        if not request or not request.user.is_authenticated:
            return None

        user = request.user

        # автор
        if obj.author == user:
            return obj.full_text

        # подписка (ВАЖНО)
        if hasattr(user, "subscription") and user.subscription.is_active:
            return obj.full_text

        return None
