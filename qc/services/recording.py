from ..models import Measurement, Report
from .calculator import calculate_report
from .grading import determine_grade


def record_measurements_and_report(sample, measurement_form):
    """Save form measurements, compute grade, and create/update the report.

    Shared by field_detect and lab_detect views to eliminate duplicated logic.
    """
    measurements = []
    for item in measurement_form.items:
        value = measurement_form.cleaned_data.get(f"item_{item.id}")
        if value is not None:
            m, _ = Measurement.objects.update_or_create(
                sample=sample, item=item,
                defaults={"raw_value": value},
            )
            measurements.append(m)

    report_data = calculate_report(sample, measurements=measurements)
    grade = determine_grade(sample, report_data, measurements=measurements)
    Report.objects.update_or_create(
        sample=sample,
        defaults={"summary": report_data, "grade": grade},
    )
