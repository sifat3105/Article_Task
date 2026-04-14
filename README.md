# Project API Guide

এই project-এ content manage করার জন্য `admin` ব্যবহার করবেন, আর frontend integration-এর জন্য `API` ব্যবহার করবেন।

## Stack

- Django
- Django REST Framework
- CKEditor 5
- Django Unfold admin
- OpenAPI / Swagger via `drf-spectacular`
- Production Docker setup with `gunicorn` + `WhiteNoise`

## Main URLs

- `GET /api/articles/`
- `GET /api/articles/<slug>/`
- `GET /api/schema/`
- `GET /api/docs/`
- `GET /admin/`
- `GET /ckeditor5/`

## Article Structure

প্রতিটি article-এ নিচের field থাকতে পারে:

- `title`
- `description`
- `introduction`
- `detailed_explanation`
- `additional_resources`
- `cover_image`
- `featured_audio`
- `featured_video`
- `youtube_url`
- `media_items`
- `actions`

## Action Inline Placeholder Flow

Frontend developer যেন বুঝতে পারে description-এর কোন word বা button clickable, সেজন্য action placeholder system যোগ করা হয়েছে।

### Admin-এ কী করবেন

1. `admin` panel-এ article create বা edit করুন।
2. `Interactive actions` inline section-এ action add করুন।
3. প্রতিটি action-এর একটি `key` থাকবে।
4. তারপর CKEditor content-এর ভেতরে এই format-এ token লিখুন:

```text
[[action:your-action-key]]
```

### Example

ধরুন action:

- `label`: `জাতীয় তথ্য বাতায়ন দেখুন`
- `key`: `national-info-portal`
- `url`: `https://bangladesh.gov.bd/`

তাহলে description-এ লিখতে পারবেন:

```html
<p>আরও জানতে [[action:national-info-portal]] ক্লিক করুন।</p>
```

## API Response Behavior

Detail API-তে raw content এবং rendered content দুইটাই থাকবে।

### Important fields

- `description`
- `description_rendered`
- `introduction`
- `introduction_rendered`
- `detailed_explanation`
- `detailed_explanation_rendered`
- `additional_resources`
- `additional_resources_rendered`
- `actions`
- `content_sections`
- `action_placeholder_format`

### `actions` array-তে কী থাকবে

প্রতিটি action object-এ থাকবে:

- `label`
- `key`
- `placeholder_tag`
- `url`
- `action_type`
- `button_style`
- `rendered_html`

### Example response shape

```json
{
  "title": "বাংলাদেশের ইতিহাস ও স্বাধীনতার যাত্রা",
  "description": "<p>... [[action:national-info-portal]] ...</p>",
  "description_rendered": "<p>... <a data-action-key=\"national-info-portal\" data-action-type=\"button\" href=\"https://bangladesh.gov.bd/\">জাতীয় তথ্য বাতায়ন দেখুন</a> ...</p>",
  "action_placeholder_format": "[[action:your-action-key]]",
  "actions": [
    {
      "label": "জাতীয় তথ্য বাতায়ন দেখুন",
      "key": "national-info-portal",
      "placeholder_tag": "[[action:national-info-portal]]",
      "url": "https://bangladesh.gov.bd/",
      "action_type": "button",
      "button_style": "primary",
      "rendered_html": "<a data-action-key=\"national-info-portal\" data-action-type=\"button\" href=\"https://bangladesh.gov.bd/\">জাতীয় তথ্য বাতায়ন দেখুন</a>"
    }
  ]
}
```

## Frontend Developer Notes

- যদি frontend directly rendered HTML use করতে চায়, তাহলে `description_rendered` বা section-এর `rendered_content` render করতে পারবে।
- যদি frontend নিজে custom component বানাতে চায়, তাহলে raw `description` parse করে `actions` array-এর `key` / `placeholder_tag` match করতে পারবে।
- `data-action-key` attribute debugging, tracking, বা analytics-এর জন্য helpful।

## Swagger / OpenAPI

API schema এবং interactive docs available:

- `/api/schema/`
- `/api/docs/`

## CORS and Hosts

Current config অনুযায়ী:

- CORS fully open
- `ALLOWED_HOSTS` wildcard

এটা development / open integration use-case-এর জন্য convenient। Production deployment-এ চাইলে পরে restrict করা যাবে।

## Existing Demo Content

Database-এ এখন Bangladesh topic-এর Bangla sample article আছে:

- `বাংলাদেশের ইতিহাস ও স্বাধীনতার যাত্রা`
- `বাংলাদেশের প্রাকৃতিক সৌন্দর্য ও পর্যটন`
- `বাংলাদেশের সংস্কৃতি, সাহিত্য ও উৎসব`

## Local Run

```bash
./venv/bin/pip install -r requirements.txt
./venv/bin/python manage.py migrate
./venv/bin/python manage.py runserver
```

## Docker Run

### Build

```bash
docker build -t project-api .
```

### Run

```bash
docker run -p 8000:8000 \
  -e DJANGO_SECRET_KEY='change-this-secret' \
  -e DJANGO_ALLOWED_HOSTS='*' \
  project-api
```

## Docker Notes

- container startup-এ `collectstatic` run হয়
- container startup-এ `migrate` run হয়
- app `gunicorn` দিয়ে serve হয়
- static files `WhiteNoise` দিয়ে serve হয়
- admin CSS এবং custom admin static production-safeভাবে serve করার মতো configure করা আছে

## Environment Variables

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `PORT`
- `GUNICORN_WORKERS`
- `GUNICORN_TIMEOUT`

## Verification

Useful commands:

```bash
./venv/bin/python manage.py check
./venv/bin/python manage.py test
./venv/bin/python manage.py collectstatic --noinput
```
