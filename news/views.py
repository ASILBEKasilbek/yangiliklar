from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
    OpenApiParameter,
    OpenApiResponse,
    OpenApiExample,
    inline_serializer,
)
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers as drf_serializers

from .models import Article, Category
from .serializers import (
    ArticleListSerializer,
    ArticleDetailSerializer,
    ArticleCreateUpdateSerializer,
    CategorySerializer,
)
from .filters import ArticleFilter, AdminArticleFilter
from .pagination import ArticlePagination


class _ErrorResponseSerializer(drf_serializers.Serializer):
    status = drf_serializers.CharField(default="error")
    code = drf_serializers.IntegerField()
    errors = drf_serializers.DictField()


def _error_response(description="Xatolik"):
    return OpenApiResponse(
        response=_ErrorResponseSerializer,
        description=description,
    )


@extend_schema(
    tags=["Admin — Yangiliklar"],
    summary=" Kategoriyalar royxati",
    description="Maqola yaratish/tahrirlashda kategoriya tanlash uchun. **" \
    "" \
    "Bearer token kerak.**",
    responses={200: CategorySerializer(many=True)},
)
class AdminCategoryListView(generics.ListAPIView):
    serializer_class = CategorySerializer
    permission_classes = [IsAdminUser]
    queryset = Category.objects.all().order_by("name")


# ── PUBLIC ────────────────────────────────────────────────────────────────────

@extend_schema(
    tags=["Yangiliklar"],
    summary="Nashr etilgan yangiliklar royxati",
    description="Faqat `published` holattagi yangiliklar. Filter, qidiruv va saralash mavjud.",
    parameters=[
        OpenApiParameter("search", OpenApiTypes.STR, description="Sarlavha yoki mazmun bo'yicha qidiruv"),
        OpenApiParameter("is_featured", OpenApiTypes.BOOL, description="Faqat tanlangan yangiliklar"),
        OpenApiParameter("is_breaking", OpenApiTypes.BOOL, description="Faqat muhim yangiliklar"),
        OpenApiParameter("ordering", OpenApiTypes.STR, description="-published_at | views_count | -views_count"),
        OpenApiParameter("page", OpenApiTypes.INT, description="Sahifa raqami"),
        OpenApiParameter("page_size", OpenApiTypes.INT, description="Sahifadagi yozuvlar soni (max 50)"),
    ],
    responses={200: ArticleListSerializer(many=True)},
)
class ArticleListView(generics.ListAPIView):
    serializer_class = ArticleListSerializer
    permission_classes = [AllowAny]
    pagination_class = ArticlePagination
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ArticleFilter
    ordering_fields = ["published_at", "views_count", "created_at"]
    ordering = ["-published_at"]

    def get_queryset(self):
        return (
            Article.objects.filter(status=Article.Status.PUBLISHED)
            .select_related("category")
            .prefetch_related("tags")
        )


@extend_schema(
    tags=["Yangiliklar"],
    summary="Bitta yangilik tafsilotlari",
    description="Slug boyicha yangilikni qaytaradi. Har safar korishlar soni 1 ga oshadi.",
    parameters=[
        OpenApiParameter("slug", OpenApiTypes.STR, location=OpenApiParameter.PATH, description="Yangilik slugi"),
    ],
    responses={
        200: ArticleDetailSerializer,
        404: _error_response("Yangilik topilmadi"),
    },
)
class ArticleDetailView(generics.RetrieveAPIView):
    serializer_class = ArticleDetailSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        return (
            Article.objects.filter(status=Article.Status.PUBLISHED)
            .select_related("category")
            .prefetch_related("tags")
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.increment_views()
        serializer = self.get_serializer(instance)
        return Response({"status": "success", "data": serializer.data})


@extend_schema(
    tags=["Yangiliklar"],
    summary="Tanlangan (featured) yangiliklar",
    description="`is_featured=True` bolgan nashr etilgan yangiliklar.",
    responses={200: ArticleListSerializer(many=True)},
)
class FeaturedArticlesView(generics.ListAPIView):
    serializer_class = ArticleListSerializer
    permission_classes = [AllowAny]
    pagination_class = ArticlePagination

    def get_queryset(self):
        return (
            Article.objects.filter(status=Article.Status.PUBLISHED, is_featured=True)
            .select_related("category")
            .prefetch_related("tags")
            .order_by("-published_at")
        )


@extend_schema(
    tags=["Yangiliklar"],
    summary="Muhim (breaking) yangiliklar",
    description="`is_breaking=True` bolgan songi 5 ta yangilik.",
    responses={200: ArticleListSerializer(many=True)},
)
class BreakingNewsView(generics.ListAPIView):
    serializer_class = ArticleListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return (
            Article.objects.filter(status=Article.Status.PUBLISHED, is_breaking=True)
            .select_related("category")
            .prefetch_related("tags")
            .order_by("-published_at")[:5]
        )

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({"status": "success", "results": serializer.data})


# ── ADMIN CRUD ────────────────────────────────────────────────────────────────

@extend_schema_view(
    get=extend_schema(
        tags=["Admin — Yangiliklar"],
        summary=" Barcha yangiliklar royxati",
        description="Draft, published, archived — barchasi. **Bearer token kerak.**",
        parameters=[
            OpenApiParameter("status", OpenApiTypes.STR, description="draft | published | archived"),
            OpenApiParameter("search", OpenApiTypes.STR, description="Qidiruv"),
            OpenApiParameter("ordering", OpenApiTypes.STR, description="-created_at | views_count"),
            OpenApiParameter("page", OpenApiTypes.INT, description="Sahifa raqami"),
            OpenApiParameter("page_size", OpenApiTypes.INT, description="Hajm (max 50)"),
        ],
        responses={
            200: ArticleListSerializer(many=True),
            401: _error_response("Token kerak"),
            403: _error_response("Admin huquqi kerak"),
        },
    ),
    post=extend_schema(
        tags=["Admin — Yangiliklar"],
        summary=" Yangi yangilik yaratish",
        description=(
            "Yangi maqola yaratadi.\n\n"
            "`status=published` — darhol ommaviy APIda korinadi\n"
            "`cover_image` — multipart/form-data orqali yuklash\n\n"
            "**Bearer token kerak.**"
        ),
        request=ArticleCreateUpdateSerializer,
        responses={
            201: ArticleDetailSerializer,
            400: _error_response("Validatsiya xatosi"),
            401: _error_response("Token kerak"),
        },
        examples=[
            OpenApiExample(
                "Yangilik yaratish misoli",
                value={
                    "title": "Sun'iy intellekt yangiliklari",
                    "summary": "Bugun sun'iy intellekt sohasida muhim yangiliklar bo'ldi.",
                    "content": "To'liq matn shu yerda...",
                    "category": 1,
                    "tags": [1, 2],
                    "status": "published",
                    "is_featured": True,
                    "is_breaking": False,
                },
                request_only=True,
            )
        ],
    ),
)
class AdminArticleListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    pagination_class = ArticlePagination
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = AdminArticleFilter
    ordering_fields = ["published_at", "created_at", "views_count"]
    ordering = ["-created_at"]

    def get_queryset(self):
        return Article.objects.select_related("category").prefetch_related("tags")

    def get_serializer_class(self):
        if self.request.method == "GET":
            return ArticleListSerializer
        return ArticleCreateUpdateSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        article = serializer.save()
        return Response(
            {
                "status": "success",
                "message": "Yangilik muvaffaqiyatli yaratildi.",
                "data": ArticleDetailSerializer(article, context={"request": request}).data,
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema_view(
    get=extend_schema(
        tags=["Admin — Yangiliklar"],
        summary=" Yangilikni korish",
        description="Slug boyicha bitta yangilik. **Bearer token kerak.**",
        responses={200: ArticleDetailSerializer, 404: _error_response("Topilmadi")},
    ),
    put=extend_schema(
        tags=["Admin — Yangiliklar"],
        summary=" Yangilikni toliq yangilash (PUT)",
        description="Barcha maydonlarni qayta yozadi. **Bearer token kerak.**",
        request=ArticleCreateUpdateSerializer,
        responses={200: ArticleDetailSerializer, 400: _error_response("Validatsiya xatosi")},
    ),
    patch=extend_schema(
        tags=["Admin — Yangiliklar"],
        summary=" Yangilikni qisman yangilash (PATCH)",
        description="Faqat yuborilgan maydonlar yangilanadi. **Bearer token kerak.**",
        request=ArticleCreateUpdateSerializer,
        responses={200: ArticleDetailSerializer, 400: _error_response("Validatsiya xatosi")},
        examples=[
            OpenApiExample("Status ozgartirish", value={"status": "published"}, request_only=True),
            OpenApiExample("Featured qilish", value={"is_featured": True}, request_only=True),
        ],
    ),
    delete=extend_schema(
        tags=["Admin — Yangiliklar"],
        summary=" Yangilikni ochirish",
        description="Yangilikni bazadan butunlay ochiradi. **Bearer token kerak.**",
        responses={
            200: inline_serializer(
                name="DeleteResponse",
                fields={
                    "status": drf_serializers.CharField(default="success"),
                    "message": drf_serializers.CharField(),
                },
            ),
            404: _error_response("Topilmadi"),
        },
    ),
)
class AdminArticleDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    lookup_field = "slug"

    def get_queryset(self):
        return Article.objects.select_related("category").prefetch_related("tags")

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return ArticleCreateUpdateSerializer
        return ArticleDetailSerializer

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = ArticleDetailSerializer(instance, context={"request": request})
        return Response({"status": "success", "data": serializer.data})

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = ArticleCreateUpdateSerializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        article = serializer.save()
        return Response(
            {
                "status": "success",
                "message": "Yangilik muvaffaqiyatli yangilandi.",
                "data": ArticleDetailSerializer(article, context={"request": request}).data,
            }
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        title = instance.title
        instance.delete()
        return Response(
            {"status": "success", "message": f'"{title}" yangiligi ochirildi.'},
            status=status.HTTP_200_OK,
        )
