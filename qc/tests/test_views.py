from django.test import TestCase, Client
from django.contrib.auth.models import User
from qc.models import Site


class DashboardViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user("tester", password="pass123")

    def test_dashboard_requires_login(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)

    def test_dashboard_renders_for_authenticated(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/dashboard.html")
