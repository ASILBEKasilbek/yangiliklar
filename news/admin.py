from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import Article, Category, Tag


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "articles_count", "created_at"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ["created_at"]

    def articles_count(self, obj):
        count = obj.articles.filter(status=Article.Status.PUBLISHED).count()
        return format_html('<b style="color:#007bff">{}</b>', count)

    articles_count.short_description = "Nashr etilgan maqolalar"


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}


class TagInline(admin.TabularInline):
    model = Article.tags.through
    extra = 1
    verbose_name = "Teg"
    verbose_name_plural = "Teglar"


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "category",
        "status_badge",
        "is_featured",
        "is_breaking",
        "views_count",
        "published_at",
        "cover_preview",
    ]
    list_filter = ["status", "is_featured", "is_breaking", "category", "published_at"]
    search_fields = ["title", "summary", "content"]
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ["views_count", "created_at", "updated_at", "cover_preview_large"]
    filter_horizontal = ["tags"]
    date_hierarchy = "published_at"
    list_per_page = 25
    save_on_top = True

    fieldsets = (
        (
            "Asosiy ma'lumotlar",
            {
                "fields": ("title", "slug", "summary", "content"),
            },
        ),
        (
            "Media",
            {
                "fields": ("cover_image", "cover_preview_large"),
            },
        ),
        (
            "Tasniflash",
            {
                "fields": ("category", "tags"),
            },
        ),
        (
            "Nashr sozlamalari",
            {
                "fields": ("status", "is_featured", "is_breaking", "published_at"),
            },
        ),
        (
            "Statistika",
            {
                "fields": ("views_count", "created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    actions = ["make_published", "make_draft", "make_featured", "remove_featured"]

    def status_badge(self, obj):
        colors = {
            Article.Status.PUBLISHED: "#28a745",
            Article.Status.DRAFT: "#ffc107",
            Article.Status.ARCHIVED: "#6c757d",
        }
        color = colors.get(obj.status, "#6c757d")
        return format_html(
            '<span style="background:{};color:#fff;padding:3px 8px;border-radius:4px;font-size:11px">{}</span>',
            color,
            obj.get_status_display(),
        )

    status_badge.short_description = "Holat"

    def cover_preview(self, obj):
        if obj.cover_image:
            return format_html(
                '<img src="{}" style="height:40px;width:60px;object-fit:cover;border-radius:4px"/>',
                obj.cover_image.url,
            )
        return "—"

    cover_preview.short_description = "Rasm"

    def cover_preview_large(self, obj):
        if obj.cover_image:
            return format_html(
                '<img src="{}" style="max-height:200px;max-width:400px;border-radius:6px"/>',
                obj.cover_image.url,
            )
        return "Rasm yuklanmagan"

    cover_preview_large.short_description = "Rasm ko'rinishi"

    @admin.action(description="Tanlangan yangiliklar nashr qilish")
    def make_published(self, request, queryset):
        updated = queryset.update(status=Article.Status.PUBLISHED)
        for article in queryset.filter(published_at__isnull=True):
            article.published_at = timezone.now()
            article.save(update_fields=["published_at"])
        self.message_user(request, f"{updated} ta yangilik nashr qilindi.")

    @admin.action(description="Tanlangan yangiliklar qoralamaga o'tkazish")
    def make_draft(self, request, queryset):
        updated = queryset.update(status=Article.Status.DRAFT)
        self.message_user(request, f"{updated} ta yangilik qoralamaga o'tkazildi.")

    @admin.action(description="Tanlangan — 'Featured' qilish")
    def make_featured(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, f"{updated} ta yangilik 'Featured' qilindi.")

    @admin.action(description="Tanlangan — 'Featured' dan olib tashlash")
    def remove_featured(self, request, queryset):
        updated = queryset.update(is_featured=False)
        self.message_user(request, f"{updated} ta yangilikdan 'Featured' olindi.")


admin.site.site_header = "Yangiliklar Boshqaruv Paneli"
admin.site.site_title = "Yangiliklar Admin"
admin.site.index_title = "Bosh sahifa"
