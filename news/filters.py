import django_filters
from .models import Article, Category, Tag


class ArticleFilter(django_filters.FilterSet):
    """Public endpoint uchun — status filtri yo'q (har doim faqat published)."""
    category = django_filters.CharFilter(field_name="category__slug", lookup_expr="exact")
    tag = django_filters.CharFilter(field_name="tags__slug", lookup_expr="exact")
    is_featured = django_filters.BooleanFilter(field_name="is_featured")
    is_breaking = django_filters.BooleanFilter(field_name="is_breaking")
    published_after = django_filters.DateTimeFilter(field_name="published_at", lookup_expr="gte")
    published_before = django_filters.DateTimeFilter(field_name="published_at", lookup_expr="lte")
    search = django_filters.CharFilter(method="filter_search")

    class Meta:
        model = Article
        fields = ["category", "tag", "is_featured", "is_breaking"]

    def filter_search(self, queryset, name, value):
        from django.db.models import Q
        return queryset.filter(
            Q(title__icontains=value) | Q(summary__icontains=value) | Q(content__icontains=value)
        )


class AdminArticleFilter(ArticleFilter):
    """Admin endpoint uchun — status filtri ham mavjud."""

    class Meta(ArticleFilter.Meta):
        fields = ArticleFilter.Meta.fields + ["status"]
