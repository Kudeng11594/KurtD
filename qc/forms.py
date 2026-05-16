from django import forms
from .models import Sample, Batch, InspectionItem


class FieldSampleForm(forms.ModelForm):
    class Meta:
        model = Sample
        fields = ["site", "rice_variety", "origin", "notes"]
        widgets = {
            "site": forms.Select(attrs={"class": "form-select"}),
            "rice_variety": forms.TextInput(attrs={"class": "form-control"}),
            "origin": forms.TextInput(attrs={"class": "form-control"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }


class MeasurementForm(forms.Form):
    """Dynamic form: one FloatField per InspectionItem."""
    def __init__(self, *args, **kwargs):
        items = kwargs.pop(
            "items",
            InspectionItem.objects.all().order_by("category", "sort_order"),
        )
        super().__init__(*args, **kwargs)
        self.items = items
        for item in items:
            self.fields[f"item_{item.id}"] = forms.FloatField(
                label=item.name,
                required=True,
                widget=forms.NumberInput(attrs={
                    "class": "form-control",
                    "step": "0.01",
                    "placeholder": item.unit,
                }),
            )

    def get_grouped_fields(self):
        """Return list of {category, category_label, fields: [{item, field}]}."""
        groups = {}
        for item in self.items:
            cat = item.category
            if cat not in groups:
                groups[cat] = {
                    "category": cat,
                    "category_label": item.get_category_display(),
                    "fields": [],
                }
            field_name = f"item_{item.id}"
            groups[cat]["fields"].append({
                "item": item,
                "field": self[field_name],
            })
        cat_order = [c[0] for c in InspectionItem.CATEGORY_CHOICES]
        return [groups[c] for c in cat_order if c in groups]


class BatchForm(forms.ModelForm):
    class Meta:
        model = Batch
        fields = ["batch_no", "rice_variety", "origin", "harvest_date", "notes"]
        widgets = {
            "batch_no": forms.TextInput(attrs={"class": "form-control"}),
            "rice_variety": forms.TextInput(attrs={"class": "form-control"}),
            "origin": forms.TextInput(attrs={"class": "form-control"}),
            "harvest_date": forms.DateInput(
                attrs={"class": "form-control", "type": "date"},
            ),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }
