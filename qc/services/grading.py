from ..models import Measurement, Standard


def determine_grade(sample, report_data):
    """
    Compare each measurement against Standard thresholds.
    Grade is determined by the lowest-performing item:
    - All items meet A standard → "A"
    - Any item only meets B or C → the lowest grade
    - No standard defined → "—"
    """
    measurements = Measurement.objects.filter(sample=sample)
    if not measurements.exists():
        return "—"

    grades_available = ["A", "B", "C"]
    final_grade = "A"

    for m in measurements:
        standards = Standard.objects.filter(item=m.item).order_by("grade_name")
        if not standards.exists():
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

        if grades_available.index(item_grade) > grades_available.index(final_grade):
            final_grade = item_grade

    return final_grade
