from django.test import TestCase
from qc.models import InspectionItem
from qc.forms import MeasurementForm


class MeasurementFormTest(TestCase):
    def setUp(self):
        self.item1 = InspectionItem.objects.create(
            code="moisture", name="水分", category="moisture",
        )
        self.item2 = InspectionItem.objects.create(
            code="broken_rice", name="碎米率", category="broken",
        )

    def test_dynamic_fields_created_per_item(self):
        form = MeasurementForm()
        self.assertIn(f"item_{self.item1.id}", form.fields)
        self.assertIn(f"item_{self.item2.id}", form.fields)

    def test_valid_data_passes(self):
        form = MeasurementForm(data={
            f"item_{self.item1.id}": 14.5,
            f"item_{self.item2.id}": 3.0,
        })
        self.assertTrue(form.is_valid())

    def test_items_property_returns_all_items(self):
        form = MeasurementForm()
        self.assertEqual(len(form.items), 2)

    def test_get_grouped_fields_returns_correct_structure(self):
        form = MeasurementForm()
        groups = form.get_grouped_fields()
        self.assertIsInstance(groups, list)
        self.assertGreaterEqual(len(groups), 1)
        for group in groups:
            self.assertIn("category", group)
            self.assertIn("category_label", group)
            self.assertIn("fields", group)

    def test_get_grouped_fields_respects_category_order(self):
        form = MeasurementForm()
        groups = form.get_grouped_fields()
        keys = [g["category"] for g in groups]
        expected_order = [c[0] for c in InspectionItem.CATEGORY_CHOICES]
        filtered = [k for k in expected_order if k in keys]
        self.assertEqual(keys, filtered)

    def test_custom_items_param(self):
        custom = InspectionItem.objects.filter(code="moisture")
        form = MeasurementForm(items=custom)
        self.assertEqual(len(form.items), 1)
        self.assertIn(f"item_{self.item1.id}", form.fields)
        self.assertNotIn(f"item_{self.item2.id}", form.fields)
