from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html, format_html_join
from django.utils import timezone
from unfold.admin import ModelAdmin, StackedInline
from unfold.decorators import display

from .models import Article, ArticleAction, ArticleMedia


admin.site.site_header = "Project Control Center"
admin.site.site_title = "Project Admin"
admin.site.index_title = "Manage articles, multimedia, and interactive content"


class ArticleMediaInline(StackedInline):
    model = ArticleMedia
    extra = 1
    ordering_field = "sort_order"
    hide_ordering_field = True
    tab = True
    fields = ("title", "media_type", "file", "external_url", "embed_url", "caption", "sort_order")


class ArticleActionInline(StackedInline):
    model = ArticleAction
    extra = 1
    ordering_field = "sort_order"
    hide_ordering_field = True
    tab = True
    readonly_fields = ("placeholder_tag_preview",)
    fields = (
        "label",
        "key",
        "placeholder_tag_preview",
        "url",
        "action_type",
        "button_style",
        "icon",
        "open_in_new_tab",
        "sort_order",
    )

    @display(description="Placeholder")
    def placeholder_tag_preview(self, obj):
        if not obj or not obj.key:
            return "Save this action once to generate a placeholder token."
        return format_html("<code>{}</code>", obj.placeholder_tag)


@admin.action(description="Publish selected articles")
def publish_selected(modeladmin, request, queryset):
    queryset.update(status=Article.PublicationStatus.PUBLISHED, published_at=timezone.now())


@admin.action(description="Move selected articles to draft")
def move_to_draft(modeladmin, request, queryset):
    queryset.update(status=Article.PublicationStatus.DRAFT)


@admin.register(Article)
class ArticleAdmin(ModelAdmin):
    compressed_fields = False
    list_filter_submit = True
    search_fields = ("title", "slug", "description")
    list_filter = ("status", "published_at", "created_at")
    list_display = (
        "title",
        "status_badge",
        "published_at",
        "media_items_total",
        "actions_total",
        "updated_at",
    )
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("cover_preview", "action_placeholder_help", "created_at", "updated_at")
    actions = [publish_selected, move_to_draft]
    inlines = [ArticleMediaInline, ArticleActionInline]
    fieldsets = (
        (
            "Overview",
            {
                "fields": (
                    ("title", "slug"),
                    ("status", "published_at"),
                    "description",
                    "action_placeholder_help",
                )
            },
        ),
        (
            "Featured Media",
            {
                "classes": ("tab",),
                "fields": (
                    "cover_preview",
                    "cover_image",
                    "featured_audio",
                    "featured_video",
                    "youtube_url",
                ),
            },
        ),
        (
            "Content Sections",
            {
                "classes": ("tab",),
                "fields": (
                    "introduction",
                    "detailed_explanation",
                    "additional_resources",
                ),
            },
        ),
        (
            "Meta",
            {
                "classes": ("tab",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.annotate(
            media_count=Count("media_items", distinct=True),
            action_count=Count("actions", distinct=True),
        )

    @display(
        description="Status",
        ordering="status",
        label={
            Article.PublicationStatus.DRAFT: "warning",
            Article.PublicationStatus.PUBLISHED: "success",
            Article.PublicationStatus.ARCHIVED: "danger",
        },
    )
    def status_badge(self, obj):
        return (obj.status, obj.get_status_display())

    @display(description="Media Items", ordering="media_count")
    def media_items_total(self, obj):
        return obj.media_count

    @display(description="Actions", ordering="action_count")
    def actions_total(self, obj):
        return obj.action_count

    @display(description="Cover preview")
    def cover_preview(self, obj):
        if not obj:
            return "Save the article first to preview the uploaded cover."
        if not obj.cover_image:
            return "No cover image uploaded yet."
        return format_html(
            '<img src="{}" alt="{}" style="max-width: 260px; border-radius: 14px;" />',
            obj.cover_image.url,
            obj.title,
        )

    @display(description="Action placeholders")
    def action_placeholder_help(self, obj):
        if not obj or not obj.pk:
            return "First save the article and its actions. Then use tokens like [[action:your-key]] inside description or any CKEditor field."

        actions = obj.actions.all()
        if not actions:
            return "Create an action first, then place its token inside description like [[action:your-key]]."

        return format_html(
            "<p>Write the following tokens inside description or section content. API will return rendered clickable HTML.</p><ul>{}</ul>",
            format_html_join(
                "",
                "<li><code>{}</code> -> {}</li>",
                ((action.placeholder_tag, action.label) for action in actions),
            ),
        )


@admin.register(ArticleMedia)
class ArticleMediaAdmin(ModelAdmin):
    search_fields = ("title", "article__title", "caption")
    list_filter = ("media_type",)
    list_display = ("title", "article", "media_type", "sort_order", "updated_at")
    list_filter_submit = True


@admin.register(ArticleAction)
class ArticleActionAdmin(ModelAdmin):
    search_fields = ("label", "article__title", "url")
    list_filter = ("action_type", "button_style", "open_in_new_tab")
    list_display = ("label", "key", "article", "action_type", "button_style", "open_in_new_tab")
    list_filter_submit = True
