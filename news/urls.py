from django.urls import path
from . import views

app_name = "news"

urlpatterns = [
    path("articles/", views.ArticleListView.as_view(), name="article-list"),
    path("articles/featured/", views.FeaturedArticlesView.as_view(), name="featured-articles"),
    path("articles/breaking/", views.BreakingNewsView.as_view(), name="breaking-news"),
    path("articles/<slug:slug>/", views.ArticleDetailView.as_view(), name="article-detail"),

    path("api/admin/categories/", views.AdminCategoryListView.as_view(), name="admin-category-list"),
    path("api/admin/articles/", views.AdminArticleListCreateView.as_view(), name="admin-article-list-create"),
    path("api/admin/articles/<slug:slug>/", views.AdminArticleDetailView.as_view(), name="admin-article-detail"),
]
