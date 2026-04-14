from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ArticleViewSet

app_name = "content"

router = DefaultRouter()
router.register("articles", ArticleViewSet, basename="article")

urlpatterns = [
    path("api/", include(router.urls)),
    path("api-auth/", include("rest_framework.urls")),
]
