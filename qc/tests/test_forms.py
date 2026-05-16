from django.test import TestCase
from qc.models import InspectionItem
from qc.forms import MeasurementForm


class MeasurementFormTest(TestCase):
    def setUp(self):
        InspectionItem.objects.create(
            code="moisture", name="水分", category="moisture",
        )

    def test_dynamic_fields_created_per_item(self):
        form = MeasurementForm()
        item = InspectionItem.objects.first()
        self.assertIn(f"item_{item.id}", form.fields)

    def test_valid_data_passes(self):
        item = InspectionItem.objects.first()
        form = MeasurementForm(data={f"item_{item.id}": 14.5})
        self.assertTrue(form.is_valid())
