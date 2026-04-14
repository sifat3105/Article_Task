# Project API Guide

এই project-এর current flow হলো: content manage করার জন্য `admin` ব্যবহার করবেন, আর frontend integration-এর জন্য `API` ব্যবহার করবেন।

## Main URLs

- `GET /api/articles/`
- `GET /api/articles/<slug>/`
- `GET /admin/`
- `GET /ckeditor5/`

## Article Structure

প্রতিটি article-এ নিচের জিনিস থাকতে পারে:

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

1. Article create বা edit করুন।
2. নিচের `Interactive actions` inline section-এ action add করুন।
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
- `data-action-key` attribute frontend debugging বা analytics-এর জন্য helpful।

## Existing Demo Content

Database-এ এখন Bangladesh topic-এর Bangla sample article আছে:

- `বাংলাদেশের ইতিহাস ও স্বাধীনতার যাত্রা`
- `বাংলাদেশের প্রাকৃতিক সৌন্দর্য ও পর্যটন`
- `বাংলাদেশের সংস্কৃতি, সাহিত্য ও উৎসব`

## Local Run

```bash
./venv/bin/python manage.py runserver
```
# Article_Task
