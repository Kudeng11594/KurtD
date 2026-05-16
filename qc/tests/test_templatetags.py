from django.test import TestCase
from qc.templatetags.qc_extras import get_item


class GetItemFilterTest(TestCase):
    def test_returns_value_for_existing_key(self):
        result = get_item({"a": 1}, "a")
        self.assertEqual(result, 1)

    def test_returns_none_for_missing_key(self):
        result = get_item({"a": 1}, "b")
        self.assertIsNone(result)

    def test_returns_value_for_numeric_key(self):
        result = get_item({0: "zero"}, 0)
        self.assertEqual(result, "zero")
