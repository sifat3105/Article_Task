from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from .models import Article, ArticleAction, ArticleMedia


class ArticleActionRenderingTests(APITestCase):
    def setUp(self):
        self.article = Article.objects.create(
            title="বাংলা অ্যাকশন টেস্ট",
            status=Article.PublicationStatus.PUBLISHED,
            description="<p>আরও জানতে [[action:bangladesh-portal]] ক্লিক করুন।</p>",
            introduction="<p>পরিচিতি অংশে [[action:download-guide]] রাখা আছে।</p>",
        )
        ArticleAction.objects.create(
            article=self.article,
            label="বাংলাদেশ পোর্টাল",
            url="https://bangladesh.gov.bd/",
            action_type=ArticleAction.ActionType.BUTTON,
            button_style=ArticleAction.ButtonStyle.PRIMARY,
            key="bangladesh-portal",
            sort_order=1,
        )
        ArticleAction.objects.create(
            article=self.article,
            label="গাইড ডাউনলোড",
            url="https://example.com/guide.pdf",
            action_type=ArticleAction.ActionType.DOWNLOAD,
            button_style=ArticleAction.ButtonStyle.GHOST,
            key="download-guide",
            sort_order=2,
        )
        ArticleMedia.objects.create(
            article=self.article,
            title="ভিডিও",
            media_type=ArticleMedia.MediaType.VIDEO,
            embed_url="https://www.youtube.com/embed/ysz5S6PUM-U",
        )

    def test_action_placeholder_renders_inside_description(self):
        response = self.client.get(
            reverse("content:article-detail", kwargs={"slug": self.article.slug})
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('data-action-key="bangladesh-portal"', response.data["description_rendered"])
        self.assertIn("বাংলাদেশ পোর্টাল", response.data["description_rendered"])
        self.assertEqual(response.data["actions"][0]["placeholder_tag"], "[[action:bangladesh-portal]]")
        self.assertIn("rendered_html", response.data["actions"][0])
        self.assertEqual(response.data["action_placeholder_format"], "[[action:your-action-key]]")

    def test_content_sections_include_rendered_content(self):
        response = self.client.get(
            reverse("content:article-detail", kwargs={"slug": self.article.slug})
        )

        self.assertEqual(response.status_code, 200)
        first_section = response.data["content_sections"][0]
        self.assertIn("rendered_content", first_section)
        self.assertIn('data-action-key="download-guide"', first_section["rendered_content"])


class SwaggerRouteTests(APITestCase):
    def test_schema_and_swagger_routes_load(self):
        client = APIClient()

        schema_response = client.get(reverse("schema"))
        swagger_response = client.get(reverse("swagger-ui"))

        self.assertEqual(schema_response.status_code, 200)
        self.assertEqual(swagger_response.status_code, 200)
        self.assertIn("openapi", schema_response.data)
        self.assertIn("swagger-ui", swagger_response.content.decode().lower())
