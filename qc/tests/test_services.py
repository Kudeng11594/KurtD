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

    def test_calculator_no_measurements(self):
        from qc.services.calculator import calculate_report
        result = calculate_report(self.sample)
        self.assertEqual(result["items"], {})
        self.assertEqual(result["categories"], {})

    def test_calculator_multiple_items_same_category(self):
        item2 = InspectionItem.objects.create(
            code="protein", name="蛋白质", unit="%",
            category="moisture",
        )
        Measurement.objects.create(
            sample=self.sample, item=self.item, raw_value=14.0,
        )
        Measurement.objects.create(
            sample=self.sample, item=item2, raw_value=7.0,
        )
        from qc.services.calculator import calculate_report
        result = calculate_report(self.sample)
        moisture_cat = result["categories"]["moisture"]
        self.assertEqual(moisture_cat["count"], 2)
        self.assertEqual(moisture_cat["avg"], 10.5)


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
        Standard.objects.create(
            grade_name="C", item=self.item, min_value=10, max_value=15,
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

    def test_grade_c_when_exceeds_b(self):
        Measurement.objects.create(
            sample=self.sample, item=self.item, raw_value=12.0,
        )
        from qc.services.grading import determine_grade
        grade = determine_grade(self.sample, {})
        self.assertEqual(grade, "C")

    def test_no_grade_when_no_measurements(self):
        from qc.services.grading import determine_grade
        grade = determine_grade(self.sample, {})
        self.assertEqual(grade, "—")

    def test_outside_all_standards_defaults_to_c(self):
        item2 = InspectionItem.objects.create(
            code="moisture", name="水分", unit="%",
            category="moisture",
        )
        Standard.objects.create(
            grade_name="Premium", item=item2, min_value=10, max_value=20,
        )
        Measurement.objects.create(
            sample=self.sample, item=self.item, raw_value=20.0,
        )
        from qc.services.grading import determine_grade
        grade = determine_grade(self.sample, {})
        self.assertEqual(grade, "C")

    def test_worst_grade_wins(self):
        item2 = InspectionItem.objects.create(
            code="moisture", name="水分", unit="%",
            category="moisture",
        )
        Standard.objects.create(
            grade_name="A", item=item2, min_value=0, max_value=20,
        )
        Measurement.objects.create(
            sample=self.sample, item=self.item, raw_value=12.0,
        )
        Measurement.objects.create(
            sample=self.sample, item=item2, raw_value=15.0,
        )
        from qc.services.grading import determine_grade
        grade = determine_grade(self.sample, {})
        self.assertEqual(grade, "C")

    def test_item_no_standards_skips_gracefully(self):
        item2 = InspectionItem.objects.create(
            code="moisture", name="水分", unit="%",
            category="moisture",
        )
        Measurement.objects.create(
            sample=self.sample, item=self.item, raw_value=3.0,
        )
        Measurement.objects.create(
            sample=self.sample, item=item2, raw_value=15.0,
        )
        from qc.services.grading import determine_grade
        grade = determine_grade(self.sample, {})
        self.assertEqual(grade, "A")
