from rest_framework import filters, viewsets

from .models import Article
from .serializers import ArticleDetailSerializer, ArticleListSerializer


class ArticleViewSet(viewsets.ReadOnlyModelViewSet):
    lookup_field = "slug"
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "slug", "description", "introduction", "detailed_explanation"]
    ordering_fields = ["title", "published_at", "created_at"]
    ordering = ["-published_at", "-created_at"]

    def get_queryset(self):
        queryset = Article.objects.prefetch_related("actions", "media_items")
        if self.request.user.is_staff:
            status = self.request.query_params.get("status")
            if status:
                queryset = queryset.filter(status=status)
            return queryset
        return queryset.published()

    def get_serializer_class(self):
        if self.action == "list":
            return ArticleListSerializer
        return ArticleDetailSerializer
