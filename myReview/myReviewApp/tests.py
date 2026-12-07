import json
from unittest.mock import MagicMock, patch

from django.test import TestCase
from django.test import override_settings

from .models import ContactMessage, Project


class PortfolioTests(TestCase):
    def test_homepage_renders_five_faqs_and_projects(self):
        project = Project.objects.create(
            title="Demo model",
            description="A sample machine learning project.",
            technologies="Python, Django",
        )

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["faqs"]), 5)
        self.assertContains(response, project.title)
        self.assertContains(response, "Django")

    def test_contact_form_saves_valid_message(self):
        response = self.client.post(
            "/contact/",
            {
                "name": "Taylor",
                "email": "taylor@example.com",
                "subject": "Project inquiry",
                "message": "I'd like to discuss a Python project.",
            },
        )

        self.assertRedirects(response, "/")
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(ContactMessage.objects.get().email, "taylor@example.com")

    def test_contact_form_rejects_invalid_email(self):
        response = self.client.post(
            "/contact/",
            {
                "name": "Taylor",
                "email": "not-an-email",
                "subject": "Project inquiry",
                "message": "A message.",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertContains(response, "Enter a valid email address.", status_code=400)

    @override_settings(OPENAI_API_KEY="")
    def test_chat_reports_missing_api_key(self):
        response = self.client.post(
            "/chat/",
            data=json.dumps({"messages": [{"role": "user", "content": "Hello"}]}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 503)
        self.assertIn("not configured", response.json()["error"])

    @override_settings(OPENAI_API_KEY="test-key", OPENAI_MODEL="test-model")
    @patch("myReviewApp.views.urllib.request.urlopen")
    def test_chat_returns_openai_reply(self, mock_urlopen):
        project = Project.objects.create(
            title="Published demo",
            description="A public portfolio project.",
            technologies="Python, Django",
        )
        api_response = MagicMock()
        api_response.__enter__.return_value.read.return_value = json.dumps(
            {"choices": [{"message": {"content": "Hello from the assistant."}}]}
        ).encode("utf-8")
        mock_urlopen.return_value = api_response

        response = self.client.post(
            "/chat/",
            data=json.dumps({"messages": [{"role": "user", "content": "Hello"}]}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"reply": "Hello from the assistant."})
        mock_urlopen.assert_called_once()
        request = mock_urlopen.call_args.args[0]
        api_payload = json.loads(request.data)
        self.assertIn(project.title, api_payload["messages"][0]["content"])

    @override_settings(OPENAI_API_KEY="test-key")
    def test_chat_rejects_invalid_payload(self):
        response = self.client.post(
            "/chat/",
            data=json.dumps({"messages": [{"role": ["user"], "content": "Hello"}]}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
