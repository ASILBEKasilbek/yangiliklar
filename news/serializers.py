from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from drf_spectacular.types import OpenApiTypes
from .models import Article, Category, Tag


class CategorySerializer(serializers.ModelSerializer):
    articles_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "articles_count"]

    @extend_schema_field(OpenApiTypes.INT)
    def get_articles_count(self, obj):
        return obj.articles.filter(status=Article.Status.PUBLISHED).count()


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name", "slug"]


class ArticleListSerializer(serializers.ModelSerializer):
    """Yangiliklar royxati uchun yengil serializer"""

    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    cover_image = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = [
            "id",
            "title",
            "slug",
            "summary",
            "cover_image",
            "category",
            "tags",
            "status",
            "is_featured",
            "is_breaking",
            "views_count",
            "published_at",
            "created_at",
        ]

    @extend_schema_field(serializers.URLField(allow_null=True))
    def get_cover_image(self, obj):
        if obj.cover_image:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.cover_image.url)
            return obj.cover_image.url
        return None


class ArticleDetailSerializer(serializers.ModelSerializer):
    """Yangilik tafsilotlari uchun toliq serializer"""

    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    cover_image = serializers.SerializerMethodField()
    related_articles = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = [
            "id",
            "title",
            "slug",
            "summary",
            "content",
            "cover_image",
            "category",
            "tags",
            "status",
            "is_featured",
            "is_breaking",
            "views_count",
            "published_at",
            "created_at",
            "updated_at",
            "related_articles",
        ]

    @extend_schema_field(serializers.URLField(allow_null=True))
    def get_cover_image(self, obj):
        if obj.cover_image:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.cover_image.url)
            return obj.cover_image.url
        return None

    @extend_schema_field(ArticleListSerializer(many=True))
    def get_related_articles(self, obj):
        """Bir xil kategoriyadan 4 ta boglik yangilik"""
        if not obj.category:
            return []
        related = (
            Article.objects.filter(
                category=obj.category,
                status=Article.Status.PUBLISHED,
            )
            .exclude(pk=obj.pk)
            .order_by("-published_at")[:4]
        )
        return ArticleListSerializer(related, many=True, context=self.context).data


class ArticleCreateUpdateSerializer(serializers.ModelSerializer):
    """Yangilik yaratish va tahrirlash uchun serializer"""

    class Meta:
        model = Article
        fields = [
            "title",
            "summary",
            "content",
            "cover_image",
            "category",
            "tags",
            "status",
            "is_featured",
            "is_breaking",
        ]

    def validate_title(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError(
                "Sarlavha kamida 5 ta belgidan iborat bolishi kerak."
            )
        return value.strip()

    def validate_summary(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError(
                "Qisqa mazmun kamida 10 ta belgidan iborat bolishi kerak."
            )
        return value.strip()
