from django.utils.html import strip_tags
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework.reverse import reverse

from .models import Article, ArticleAction, ArticleMedia


class AbsoluteFileUrlMixin:
    def build_url(self, file_field) -> str:
        if not file_field:
            return ""

        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(file_field.url)
        return file_field.url


class ArticleMediaSerializer(AbsoluteFileUrlMixin, serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()
    source_url = serializers.SerializerMethodField()

    class Meta:
        model = ArticleMedia
        fields = (
            "id",
            "title",
            "media_type",
            "file_url",
            "external_url",
            "embed_url",
            "source_url",
            "caption",
            "sort_order",
        )

    def get_file_url(self, obj) -> str:
        return self.build_url(obj.file)

    def get_source_url(self, obj) -> str:
        if obj.file:
            return self.build_url(obj.file)
        return obj.external_url or obj.embed_url


class ArticleActionSerializer(serializers.ModelSerializer):
    placeholder_tag = serializers.CharField(read_only=True)
    rendered_html = serializers.SerializerMethodField()

    class Meta:
        model = ArticleAction
        fields = (
            "id",
            "label",
            "key",
            "placeholder_tag",
            "url",
            "action_type",
            "button_style",
            "icon",
            "open_in_new_tab",
            "sort_order",
            "rendered_html",
        )

    def get_rendered_html(self, obj) -> str:
        return obj.render_inline_html()


class ArticleListSerializer(AbsoluteFileUrlMixin, serializers.ModelSerializer):
    cover_image_url = serializers.SerializerMethodField()
    description_preview = serializers.SerializerMethodField()
    api_url = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = (
            "id",
            "title",
            "slug",
            "status",
            "cover_image_url",
            "youtube_url",
            "published_at",
            "description_preview",
            "api_url",
        )

    def get_cover_image_url(self, obj) -> str:
        return self.build_url(obj.cover_image)

    def get_description_preview(self, obj) -> str:
        return strip_tags(obj.description or "")[:220]

    def get_api_url(self, obj) -> str:
        request = self.context.get("request")
        return reverse("content:article-detail", kwargs={"slug": obj.slug}, request=request)


class ArticleDetailSerializer(AbsoluteFileUrlMixin, serializers.ModelSerializer):
    cover_image_url = serializers.SerializerMethodField()
    featured_audio_url = serializers.SerializerMethodField()
    featured_video_url = serializers.SerializerMethodField()
    youtube_embed_url = serializers.CharField(read_only=True)
    description_rendered = serializers.CharField(source="rendered_description", read_only=True)
    introduction_rendered = serializers.CharField(source="rendered_introduction", read_only=True)
    detailed_explanation_rendered = serializers.CharField(
        source="rendered_detailed_explanation",
        read_only=True,
    )
    additional_resources_rendered = serializers.CharField(
        source="rendered_additional_resources",
        read_only=True,
    )
    media_items = ArticleMediaSerializer(many=True, read_only=True)
    actions = ArticleActionSerializer(many=True, read_only=True)
    content_sections = serializers.SerializerMethodField()
    action_placeholder_format = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = (
            "id",
            "title",
            "slug",
            "status",
            "cover_image_url",
            "featured_audio_url",
            "featured_video_url",
            "youtube_url",
            "youtube_embed_url",
            "description",
            "description_rendered",
            "introduction",
            "introduction_rendered",
            "detailed_explanation",
            "detailed_explanation_rendered",
            "additional_resources",
            "additional_resources_rendered",
            "action_placeholder_format",
            "content_sections",
            "published_at",
            "created_at",
            "updated_at",
            "media_items",
            "actions",
        )

    def get_cover_image_url(self, obj) -> str:
        return self.build_url(obj.cover_image)

    def get_featured_audio_url(self, obj) -> str:
        return self.build_url(obj.featured_audio)

    def get_featured_video_url(self, obj) -> str:
        return self.build_url(obj.featured_video)

    @extend_schema_field(serializers.JSONField)
    def get_content_sections(self, obj) -> list[dict]:
        return [section for section in obj.content_sections if section["content"]]

    def get_action_placeholder_format(self, obj) -> str:
        return "[[action:your-action-key]]"
