from django.test import TestCase, Client
from django.contrib.auth.models import User
from qc.models import Site, Batch, Sample, Measurement, InspectionItem, Report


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


class FieldDetectViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user("tester", password="pass123")
        self.site = Site.objects.create(name="测试站", type="station")
        self.item = InspectionItem.objects.create(
            code="moisture", name="水分", unit="%",
            category="moisture",
        )

    def test_field_detect_requires_login(self):
        response = self.client.get("/detect/field/")
        self.assertEqual(response.status_code, 302)

    def test_field_detect_get_renders_form(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.get("/detect/field/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/field_detect/form.html")
        self.assertIn("sample_form", response.context)
        self.assertIn("measurement_form", response.context)

    def test_field_detect_post_valid_creates_sample_and_report(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.post("/detect/field/", {
            "site": self.site.id,
            "rice_variety": "长粒香",
            f"item_{self.item.id}": 14.5,
        })
        self.assertEqual(response.status_code, 302)
        sample = Sample.objects.first()
        self.assertIsNotNone(sample)
        self.assertEqual(sample.status, "completed")
        self.assertEqual(sample.operator, self.user)
        self.assertTrue(Measurement.objects.filter(sample=sample).exists())
        self.assertTrue(Report.objects.filter(sample=sample).exists())

    def test_field_detect_post_invalid_rerenders_form(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.post("/detect/field/", {
            "site": 9999,
        })
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/field_detect/form.html")

    def test_field_result_shows_measurements(self):
        self.client.login(username="tester", password="pass123")
        sample = Sample.objects.create(
            site=self.site, operator=self.user, status="completed")
        Measurement.objects.create(
            sample=sample, item=self.item, raw_value=14.5)
        response = self.client.get(f"/detect/field/{sample.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/field_detect/result.html")

    def test_field_result_404_for_missing(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.get("/detect/field/9999/")
        self.assertEqual(response.status_code, 404)


class LabDetectViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user("tester", password="pass123")
        self.item = InspectionItem.objects.create(
            code="moisture", name="水分", unit="%",
            category="moisture",
        )

    def test_batch_list_requires_login(self):
        response = self.client.get("/detect/lab/")
        self.assertEqual(response.status_code, 302)

    def test_batch_list_shows_batches(self):
        self.client.login(username="tester", password="pass123")
        Batch.objects.create(batch_no="B001", rice_variety="长粒香")
        response = self.client.get("/detect/lab/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/lab_detect/batch_list.html")
        self.assertContains(response, "B001")

    def test_batch_list_empty(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.get("/detect/lab/")
        self.assertEqual(response.status_code, 200)

    def test_batch_create_get_renders_form(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.get("/detect/lab/create/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/lab_detect/batch_create.html")
        self.assertIn("form", response.context)

    def test_batch_create_post_valid_creates_batch(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.post("/detect/lab/create/", {
            "batch_no": "B002",
            "rice_variety": "稻花香",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Batch.objects.filter(batch_no="B002").exists())

    def test_batch_create_post_invalid_rerenders(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.post("/detect/lab/create/", {})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/lab_detect/batch_create.html")

    def test_batch_detail_404(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.get("/detect/lab/9999/")
        self.assertEqual(response.status_code, 404)

    def test_batch_detail_shows_samples(self):
        self.client.login(username="tester", password="pass123")
        batch = Batch.objects.create(batch_no="B003", rice_variety="长粒香")
        Sample.objects.create(batch=batch)
        response = self.client.get(f"/detect/lab/{batch.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/lab_detect/batch_detail.html")
        self.assertEqual(len(response.context["samples"]), 1)

    def test_batch_detail_add_sample(self):
        self.client.login(username="tester", password="pass123")
        batch = Batch.objects.create(batch_no="B004", rice_variety="长粒香")
        response = self.client.post(
            f"/detect/lab/{batch.id}/",
            {"add_sample": "1", "count": 3},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Sample.objects.filter(batch=batch).count(), 3)

    def test_lab_sample_form_get_renders(self):
        self.client.login(username="tester", password="pass123")
        batch = Batch.objects.create(batch_no="B005", rice_variety="长粒香")
        sample = Sample.objects.create(batch=batch)
        response = self.client.get(
            f"/detect/lab/{batch.id}/sample/{sample.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/lab_detect/sample_form.html")

    def test_lab_sample_form_get_with_existing_data(self):
        self.client.login(username="tester", password="pass123")
        batch = Batch.objects.create(batch_no="B006", rice_variety="长粒香")
        sample = Sample.objects.create(batch=batch)
        Measurement.objects.create(
            sample=sample, item=self.item, raw_value=15.0)
        response = self.client.get(
            f"/detect/lab/{batch.id}/sample/{sample.id}/")
        self.assertEqual(response.status_code, 200)
        field_name = f"item_{self.item.id}"
        initial = response.context["measurement_form"].initial
        self.assertIn(field_name, initial)
        self.assertEqual(initial[field_name], 15.0)

    def test_lab_sample_form_post_valid(self):
        self.client.login(username="tester", password="pass123")
        batch = Batch.objects.create(batch_no="B007", rice_variety="长粒香")
        sample = Sample.objects.create(batch=batch)
        response = self.client.post(
            f"/detect/lab/{batch.id}/sample/{sample.id}/",
            {f"item_{self.item.id}": 14.0},
        )
        self.assertEqual(response.status_code, 302)
        sample.refresh_from_db()
        self.assertEqual(sample.status, "completed")
        self.assertTrue(Measurement.objects.filter(sample=sample).exists())
        self.assertTrue(Report.objects.filter(sample=sample).exists())

    def test_lab_sample_form_post_invalid_rerenders(self):
        self.client.login(username="tester", password="pass123")
        batch = Batch.objects.create(batch_no="B008", rice_variety="长粒香")
        sample = Sample.objects.create(batch=batch)
        response = self.client.post(
            f"/detect/lab/{batch.id}/sample/{sample.id}/",
            {f"item_{self.item.id}": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/lab_detect/sample_form.html")


class SampleListViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user("tester", password="pass123")
        self.site = Site.objects.create(name="测试站", type="station")

    def test_sample_list_requires_login(self):
        response = self.client.get("/samples/")
        self.assertEqual(response.status_code, 302)

    def test_sample_list_empty(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.get("/samples/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/samples/list.html")

    def test_sample_list_shows_all_samples(self):
        self.client.login(username="tester", password="pass123")
        Sample.objects.create(site=self.site, operator=self.user)
        Sample.objects.create(site=self.site, operator=self.user)
        response = self.client.get("/samples/")
        self.assertEqual(len(response.context["samples"]), 2)

    def test_sample_list_filter_by_site(self):
        self.client.login(username="tester", password="pass123")
        site2 = Site.objects.create(name="加工厂", type="plant")
        Sample.objects.create(site=self.site, operator=self.user)
        Sample.objects.create(site=site2, operator=self.user)
        response = self.client.get(f"/samples/?site={self.site.id}")
        self.assertEqual(len(response.context["samples"]), 1)

    def test_sample_list_filter_by_status(self):
        self.client.login(username="tester", password="pass123")
        Sample.objects.create(
            site=self.site, operator=self.user, status="pending")
        Sample.objects.create(
            site=self.site, operator=self.user, status="completed")
        response = self.client.get("/samples/?status=completed")
        self.assertEqual(len(response.context["samples"]), 1)

    def test_sample_list_search(self):
        self.client.login(username="tester", password="pass123")
        s1 = Sample.objects.create(site=self.site, operator=self.user)
        Sample.objects.create(site=self.site, operator=self.user)
        response = self.client.get(f"/samples/?q={s1.sample_no}")
        self.assertEqual(len(response.context["samples"]), 1)

    def test_sample_detail_404(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.get("/samples/9999/")
        self.assertEqual(response.status_code, 404)

    def test_sample_detail_shows_measurements(self):
        self.client.login(username="tester", password="pass123")
        sample = Sample.objects.create(
            site=self.site, operator=self.user, status="completed")
        item = InspectionItem.objects.create(
            code="moisture", name="水分", category="moisture")
        Measurement.objects.create(
            sample=sample, item=item, raw_value=14.5)
        response = self.client.get(f"/samples/{sample.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/samples/detail.html")
        self.assertEqual(len(response.context["measurements"]), 1)


class ReportViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user("tester", password="pass123")
        self.site = Site.objects.create(name="测试站", type="station")

    def _create_report(self, grade="A"):
        sample = Sample.objects.create(
            site=self.site, operator=self.user, status="completed")
        return Report.objects.create(sample=sample, summary={}, grade=grade)

    def test_report_list_requires_login(self):
        response = self.client.get("/reports/")
        self.assertEqual(response.status_code, 302)

    def test_report_list_empty(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.get("/reports/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/reports/list.html")

    def test_report_list_shows_all(self):
        self.client.login(username="tester", password="pass123")
        self._create_report("A")
        self._create_report("B")
        response = self.client.get("/reports/")
        self.assertEqual(len(response.context["reports"]), 2)

    def test_report_list_filter_by_grade(self):
        self.client.login(username="tester", password="pass123")
        self._create_report("A")
        self._create_report("B")
        response = self.client.get("/reports/?grade=A")
        self.assertEqual(len(response.context["reports"]), 1)

    def test_report_list_search(self):
        self.client.login(username="tester", password="pass123")
        report = self._create_report("A")
        response = self.client.get(
            f"/reports/?q={report.sample.sample_no}")
        self.assertEqual(len(response.context["reports"]), 1)

    def test_report_detail_404(self):
        self.client.login(username="tester", password="pass123")
        response = self.client.get("/reports/9999/")
        self.assertEqual(response.status_code, 404)

    def test_report_detail_shows_report(self):
        self.client.login(username="tester", password="pass123")
        report = self._create_report("A")
        response = self.client.get(f"/reports/{report.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "qc/reports/detail.html")
        self.assertEqual(response.context["report"], report)
