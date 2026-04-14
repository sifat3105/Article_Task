import re
from urllib.parse import parse_qs, urlparse

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.forms.utils import flatatt
from django.urls import reverse
from django.utils.functional import cached_property
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils import timezone
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field


IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "webp", "gif"]
AUDIO_EXTENSIONS = ["mp3", "wav", "ogg", "m4a"]
VIDEO_EXTENSIONS = ["mp4", "mov", "avi", "mkv", "webm"]
DOCUMENT_EXTENSIONS = ["pdf", "doc", "docx", "ppt", "pptx", "xls", "xlsx"]
ACTION_PLACEHOLDER_PATTERN = re.compile(r"\[\[action:(?P<key>[a-z0-9-]+)\]\]")


def build_article_path(instance, filename, folder):
    article = getattr(instance, "article", None) or instance
    slug_source = getattr(article, "slug", "") or slugify(getattr(article, "title", "")) or "article"
    return f"articles/{slug_source}/{folder}/{filename}"


def article_cover_upload_to(instance, filename):
    return build_article_path(instance, filename, "cover")


def article_audio_upload_to(instance, filename):
    return build_article_path(instance, filename, "audio")


def article_video_upload_to(instance, filename):
    return build_article_path(instance, filename, "video")


def article_media_upload_to(instance, filename):
    return build_article_path(instance, filename, instance.media_type)


def youtube_embed_url(url):
    if not url:
        return ""

    parsed = urlparse(url)
    host = parsed.netloc.lower()

    if "youtu.be" in host:
        video_id = parsed.path.strip("/")
        return f"https://www.youtube.com/embed/{video_id}" if video_id else url

    if "youtube.com" in host:
        if "/embed/" in parsed.path:
            return url
        video_id = parse_qs(parsed.query).get("v", [None])[0]
        if video_id:
            return f"https://www.youtube.com/embed/{video_id}"

    return url


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class ArticleQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status=Article.PublicationStatus.PUBLISHED)


class Article(TimestampedModel):
    class PublicationStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    cover_image = models.ImageField(upload_to=article_cover_upload_to, blank=True, null=True)
    featured_audio = models.FileField(
        upload_to=article_audio_upload_to,
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=AUDIO_EXTENSIONS)],
    )
    featured_video = models.FileField(
        upload_to=article_video_upload_to,
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=VIDEO_EXTENSIONS)],
    )
    youtube_url = models.URLField(blank=True)
    description = CKEditor5Field("Description", config_name="extends", blank=True)
    introduction = CKEditor5Field("Introduction", config_name="extends", blank=True)
    detailed_explanation = CKEditor5Field("Detailed explanation", config_name="extends", blank=True)
    additional_resources = CKEditor5Field("Additional resources", config_name="extends", blank=True)
    status = models.CharField(
        max_length=20,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
        db_index=True,
    )
    published_at = models.DateTimeField(blank=True, null=True, db_index=True)

    objects = ArticleQuerySet.as_manager()

    class Meta:
        ordering = ("-published_at", "-created_at")
        verbose_name = "Article"
        verbose_name_plural = "Articles"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("content:article-detail", kwargs={"slug": self.slug})

    @property
    def youtube_embed_url(self):
        return youtube_embed_url(self.youtube_url)

    @cached_property
    def action_lookup(self):
        return {action.key: action for action in self.actions.all() if action.key}

    def render_content_with_actions(self, content):
        if not content:
            return ""

        def replace_placeholder(match):
            action = self.action_lookup.get(match.group("key"))
            if not action:
                return match.group(0)
            return action.render_inline_html()

        return mark_safe(ACTION_PLACEHOLDER_PATTERN.sub(replace_placeholder, content))

    @property
    def rendered_description(self):
        return self.render_content_with_actions(self.description)

    @property
    def rendered_introduction(self):
        return self.render_content_with_actions(self.introduction)

    @property
    def rendered_detailed_explanation(self):
        return self.render_content_with_actions(self.detailed_explanation)

    @property
    def rendered_additional_resources(self):
        return self.render_content_with_actions(self.additional_resources)

    @property
    def content_sections(self):
        return [
            {
                "key": "introduction",
                "title": "Introduction",
                "content": self.introduction,
                "rendered_content": self.rendered_introduction,
            },
            {
                "key": "detailed_explanation",
                "title": "Detailed Explanation",
                "content": self.detailed_explanation,
                "rendered_content": self.rendered_detailed_explanation,
            },
            {
                "key": "additional_resources",
                "title": "Additional Resources",
                "content": self.additional_resources,
                "rendered_content": self.rendered_additional_resources,
            },
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or "article"
            candidate = base_slug
            counter = 2
            while Article.objects.exclude(pk=self.pk).filter(slug=candidate).exists():
                candidate = f"{base_slug}-{counter}"
                counter += 1
            self.slug = candidate

        if self.status == self.PublicationStatus.PUBLISHED and not self.published_at:
            self.published_at = timezone.now()

        super().save(*args, **kwargs)


class ArticleMedia(TimestampedModel):
    class MediaType(models.TextChoices):
        IMAGE = "image", "Image"
        AUDIO = "audio", "Audio"
        VIDEO = "video", "Video"
        DOCUMENT = "document", "Document"

    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="media_items")
    title = models.CharField(max_length=255)
    media_type = models.CharField(max_length=20, choices=MediaType.choices)
    file = models.FileField(upload_to=article_media_upload_to, blank=True, null=True)
    external_url = models.URLField(blank=True)
    embed_url = models.URLField(blank=True, help_text="Embeddable URL, like a YouTube or Vimeo iframe source.")
    caption = models.CharField(max_length=255, blank=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("sort_order", "title")
        verbose_name = "Media item"
        verbose_name_plural = "Media items"

    def __str__(self):
        return f"{self.article.title} - {self.title}"

    @property
    def source_url(self):
        if self.file:
            return self.file.url
        return self.external_url or self.embed_url

    def clean(self):
        super().clean()
        if not any([self.file, self.external_url, self.embed_url]):
            raise ValidationError(
                {"file": "Add a file or provide an external/embed URL for this media item."}
            )

        if self.file:
            extension = self.file.name.rsplit(".", 1)[-1].lower()
            allowed_by_type = {
                self.MediaType.IMAGE: IMAGE_EXTENSIONS,
                self.MediaType.AUDIO: AUDIO_EXTENSIONS,
                self.MediaType.VIDEO: VIDEO_EXTENSIONS,
                self.MediaType.DOCUMENT: DOCUMENT_EXTENSIONS,
            }
            allowed_extensions = allowed_by_type.get(self.media_type, [])
            if allowed_extensions and extension not in allowed_extensions:
                raise ValidationError(
                    {
                        "file": f"{self.get_media_type_display()} files must use one of: {', '.join(allowed_extensions)}."
                    }
                )


class ArticleAction(TimestampedModel):
    class ActionType(models.TextChoices):
        BUTTON = "button", "Button"
        LINK = "link", "Hyperlink"
        DOWNLOAD = "download", "Download"
        PLAY = "play", "Play media"

    class ButtonStyle(models.TextChoices):
        PRIMARY = "primary", "Primary"
        SECONDARY = "secondary", "Secondary"
        GHOST = "ghost", "Ghost"

    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="actions")
    label = models.CharField(max_length=120)
    key = models.SlugField(
        max_length=120,
        blank=True,
        default="",
        help_text="Use this key inside CKEditor content as [[action:your-key]]. Leave blank to auto-generate from label.",
    )
    url = models.URLField()
    action_type = models.CharField(max_length=20, choices=ActionType.choices, default=ActionType.BUTTON)
    button_style = models.CharField(
        max_length=20,
        choices=ButtonStyle.choices,
        default=ButtonStyle.PRIMARY,
    )
    icon = models.CharField(max_length=50, blank=True, help_text="Optional icon keyword or label.")
    open_in_new_tab = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("sort_order", "label")
        verbose_name = "Interactive action"
        verbose_name_plural = "Interactive actions"

    def __str__(self):
        return f"{self.article.title} - {self.label}"

    @property
    def placeholder_tag(self):
        if not self.key:
            return ""
        return f"[[action:{self.key}]]"

    def render_inline_html(self):
        classes = ["inline-action"]
        if self.action_type in {self.ActionType.BUTTON, self.ActionType.DOWNLOAD, self.ActionType.PLAY}:
            classes.extend(["inline-action--button", f"inline-action--{self.button_style}"])
        else:
            classes.extend(["inline-action--link", f"inline-action--{self.button_style}"])

        attrs = {
            "href": self.url,
            "class": " ".join(classes),
            "data-action-key": self.key,
            "data-action-type": self.action_type,
        }

        if self.open_in_new_tab:
            attrs["target"] = "_blank"
            attrs["rel"] = "noopener noreferrer"

        if self.action_type == self.ActionType.DOWNLOAD:
            attrs["download"] = ""

        return format_html("<a{}>{}</a>", mark_safe(flatatt(attrs)), self.label)

    def save(self, *args, **kwargs):
        base_key = slugify(self.key or self.label) or "action"
        candidate = base_key
        counter = 2

        if self.article_id:
            while (
                ArticleAction.objects.exclude(pk=self.pk)
                .filter(article_id=self.article_id, key=candidate)
                .exists()
            ):
                candidate = f"{base_key}-{counter}"
                counter += 1

        self.key = candidate
        super().save(*args, **kwargs)
