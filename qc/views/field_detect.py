from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import Sample, Measurement, InspectionItem, Report
from ..forms import FieldSampleForm, MeasurementForm
from ..services.calculator import calculate_report
from ..services.grading import determine_grade


@login_required
def field_detect(request):
    if request.method == "POST":
        sample_form = FieldSampleForm(request.POST)
        measurement_form = MeasurementForm(request.POST)
        if sample_form.is_valid() and measurement_form.is_valid():
            sample = sample_form.save(commit=False)
            sample.operator = request.user
            sample.status = "completed"
            sample.save()

            for item in measurement_form.items:
                value = measurement_form.cleaned_data.get(f"item_{item.id}")
                if value is not None:
                    Measurement.objects.create(
                        sample=sample, item=item, raw_value=value,
                    )

            report_data = calculate_report(sample)
            grade = determine_grade(sample, report_data)
            Report.objects.create(sample=sample, summary=report_data, grade=grade)

            messages.success(request, f"样本 {sample.sample_no} 检测完成")
            return redirect("field_result", sample_id=sample.id)
    else:
        sample_form = FieldSampleForm()
        measurement_form = MeasurementForm()

    return render(request, "qc/field_detect/form.html", {
        "sample_form": sample_form,
        "measurement_form": measurement_form,
    })


@login_required
def field_result(request, sample_id):
    sample = get_object_or_404(
        Sample.objects.select_related("site", "report"),
        id=sample_id,
    )
    measurements = Measurement.objects.filter(
        sample=sample
    ).select_related("item").order_by("item__category", "item__sort_order")
    return render(request, "qc/field_detect/result.html", {
        "sample": sample,
        "measurements": measurements,
    })
