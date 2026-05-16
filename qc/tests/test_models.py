from django.test import TestCase
from django.contrib.auth.models import User
from qc.models import Site, Batch, Sample


class SampleModelTest(TestCase):
    def setUp(self):
        self.site = Site.objects.create(name="测试站", type="station")
        self.user = User.objects.create_user("tester", password="pass123")

    def test_field_sample_auto_numbering(self):
        s = Sample.objects.create(site=self.site, operator=self.user)
        self.assertTrue(s.sample_no.startswith("F"))
        self.assertEqual(len(s.sample_no), 6)

    def test_lab_sample_auto_numbering(self):
        batch = Batch.objects.create(batch_no="B001", rice_variety="长粒香")
        s = Sample.objects.create(batch=batch)
        self.assertTrue(s.sample_no.startswith("L"))

    def test_sample_status_defaults_to_pending(self):
        s = Sample.objects.create(site=self.site, operator=self.user)
        self.assertEqual(s.status, "pending")
