from django.test import TestCase
from qc.models import Sample, Measurement, InspectionItem, Standard


class CalculatorTest(TestCase):
    def setUp(self):
        self.sample = Sample.objects.create(sample_no="T001")
        self.item = InspectionItem.objects.create(
            code="moisture", name="水分", unit="%",
            category="moisture",
        )

    def test_calculator_returns_summary(self):
        Measurement.objects.create(
            sample=self.sample, item=self.item, raw_value=14.5,
        )
        from qc.services.calculator import calculate_report
        result = calculate_report(self.sample)
        self.assertIn("items", result)
        self.assertIn("categories", result)
        self.assertEqual(
            result["items"]["moisture"]["value"], 14.5,
        )


class GradingTest(TestCase):
    def setUp(self):
        self.sample = Sample.objects.create(sample_no="T002")
        self.item = InspectionItem.objects.create(
            code="broken_rice", name="碎米率", unit="%",
            category="broken",
        )
        Standard.objects.create(
            grade_name="A", item=self.item, min_value=0, max_value=5,
        )
        Standard.objects.create(
            grade_name="B", item=self.item, min_value=5, max_value=10,
        )

    def test_grade_a_when_within_threshold(self):
        Measurement.objects.create(
            sample=self.sample, item=self.item, raw_value=3.0,
        )
        from qc.services.grading import determine_grade
        grade = determine_grade(self.sample, {})
        self.assertEqual(grade, "A")

    def test_grade_b_when_exceeds_a(self):
        Measurement.objects.create(
            sample=self.sample, item=self.item, raw_value=7.0,
        )
        from qc.services.grading import determine_grade
        grade = determine_grade(self.sample, {})
        self.assertEqual(grade, "B")
