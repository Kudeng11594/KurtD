from ..models import Measurement, Standard


def determine_grade(sample, report_data, measurements=None):
    """
    Compare each measurement against Standard thresholds.
    Grade is determined by the lowest-performing item:
    - All items meet A standard → "A"
    - Any item only meets B or C → the lowest grade
    - No standard defined → "—"
    """
    if measurements is None:
        measurements = Measurement.objects.filter(sample=sample)
    if not measurements:
        return "—"

    grades_available = ["A", "B", "C"]
    final_grade = "A"

    item_ids = [m.item_id for m in measurements]
    all_standards = Standard.objects.filter(
        item_id__in=item_ids
    ).order_by("item_id", "grade_name")
    standards_by_item = {}
    for std in all_standards:
        standards_by_item.setdefault(std.item_id, []).append(std)

    for m in measurements:
        standards = standards_by_item.get(m.item_id, [])
        if not standards:
            continue

        item_grade = None
        for std in standards:
            meets_min = std.min_value is None or m.raw_value >= std.min_value
            meets_max = std.max_value is None or m.raw_value <= std.max_value
            if meets_min and meets_max:
                item_grade = std.grade_name
                break

        if item_grade is None:
            item_grade = "C"

        if item_grade in grades_available:
            if grades_available.index(item_grade) > grades_available.index(final_grade):
                final_grade = item_grade

    return final_grade
