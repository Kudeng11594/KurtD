from ..models import Measurement


def calculate_report(sample, measurements=None):
    """
    Aggregate measurements for a sample into a report summary.
    Returns dict with per-item values and category-level stats.
    """
    if measurements is None:
        measurements = Measurement.objects.filter(
            sample=sample
        ).select_related("item")

    summary = {
        "items": {},
        "categories": {},
        "sample_no": sample.sample_no,
        "test_date": sample.test_date.isoformat() if sample.test_date else None,
    }

    for m in measurements:
        cat = m.item.category
        summary["items"][m.item.code] = {
            "name": m.item.name,
            "value": m.raw_value,
            "unit": m.item.unit,
            "category": cat,
        }
        if cat not in summary["categories"]:
            summary["categories"][cat] = {"name": m.item.get_category_display(), "values": []}
        summary["categories"][cat]["values"].append(m.raw_value)

    for cat, data in summary["categories"].items():
        vals = data["values"]
        summary["categories"][cat].update({
            "avg": round(sum(vals) / len(vals), 2) if vals else 0,
            "min": min(vals) if vals else 0,
            "max": max(vals) if vals else 0,
            "count": len(vals),
        })
        del data["values"]

    return summary
